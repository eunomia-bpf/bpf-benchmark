#!/usr/bin/env python3
"""Inspect retained Cilium inputs and run17 records without executing programs."""
import collections, csv, hashlib, json, re, subprocess
from pathlib import Path
from elftools.elf.elffile import ELFFile

ROOT = Path('/workspaces/repository')
OUT = ROOT / 'kprog/results/perf-analysis/pacilium'
PRIOR = ROOT / 'kprog/results/arm64-slow-attribution-20261202'
CUR = ROOT / '.cache/qemu-arm64-root/artifacts/user/native-bpf/arm64/cilium'
OLD = Path('/workspaces/kprog-raw/arm64-prev-version-x26-20261201/stage/cilium')
RECIPE = '5aac302f8b5727f564252445d048fffe06724447'
HIST = 'bd6fae74be'
RUN = 'arm64_qemu_corpus_19700101_000002_441202'
APP = PRIOR / 'raw' / RUN / 'details/apps/cilium__agent.json'
LOG = APP.parent.parent / 'shim-logs/cilium__agent.post_rejit.log'

def command(args):
    return subprocess.check_output(args, cwd=ROOT, text=True, stdin=subprocess.DEVNULL)

def gitfile(rev, name):
    return command(['git', 'show', rev + ':' + name])

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def write(name, rows):
    assert rows, name
    with (OUT / name).open('w') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])[1:] + list(rows[0])[:1], delimiter='\t', lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

inputs = []
numeric_sites = []
def record(path):
    inputs.append(dict(path=str(path), bytes=path.stat().st_size, sha256=sha(path)))

recipe_receipt = ROOT / 'kprog/results/bench-path-diff-20261201/root-i-build/result.json'
receipt = json.loads(recipe_receipt.read_text())
assert receipt['source_commit'] == RECIPE
for p in (APP, LOG, recipe_receipt):
    record(p)
manifests, object_rows, function_rows, sites, disassemblies = {}, [], [], [], {}
for version, base in [('run17', CUR), ('may-source-x26', OLD)]:
    manifest = base / 'manifest.json'
    record(manifest)
    manifests[version] = json.loads(manifest.read_text())['objects']
    if version == 'run17':
        assert sha(manifest) == receipt['native_p_hashes']['cilium/manifest.json']
    for path in sorted(base.glob('*.native.o')):
        record(path)
        if version == 'run17':
            assert sha(path) == receipt['native_p_hashes']['cilium/' + path.name]
        dis = command(['taskset', '-c', '8,9', 'llvm-objdump-18', '-dr', '--mattr=+lse',
                       '--no-show-raw-insn', str(path)])
        instructions = {}
        for line in dis.splitlines():
            m = re.match(r'\s*([0-9a-f]+):\s+([a-z][a-z0-9.]*)\s*(.*)', line)
            if m:
                instructions[int(m[1], 16)] = (m[2], m[3], line)
        with path.open('rb') as f:
            elf = ELFFile(f)
            symbols = elf.get_section_by_name('.symtab')
            funcs = [s for s in symbols.iter_symbols()
                     if s['st_info']['type'] == 'STT_FUNC' and isinstance(s['st_shndx'], int) and s['st_size']]
            relocs = []
            for sec in elf.iter_sections():
                if sec['sh_type'] != 'SHT_RELA':
                    continue
                target_symbols = elf.get_section(sec['sh_link'])
                for r in sec.iter_relocations():
                    target = target_symbols.get_symbol(r['r_info_sym'])
                    relocs.append((sec['sh_info'], r['r_offset'], r['r_info_type'], target))
            code_bytes = sum(s['sh_size'] for s in elf.iter_sections() if s['sh_flags'] & 4)
            object_rows.append(dict(version=version, object=path.name, sha256=sha(path),
                executable_bytes=code_bytes, function_symbols=len(funcs),
                manifest_entries=sum(e['native_object'] == path.name for e in manifests[version])))
            for fn in funcs:
                begin, end = fn['st_value'], fn['st_value'] + fn['st_size']
                ins = [(at, *v) for at,v in instructions.items() if begin <= at < end]
                calls = [(at,kind,target) for sec,at,kind,target in relocs
                         if sec == fn['st_shndx'] and begin <= at < end and kind in (282,283)]
                named = collections.Counter(t.name for at,kind,t in calls)
                data_refs = sorted({t.name for sec,at,kind,t in relocs
                                   if sec == fn['st_shndx'] and begin <= at < end and kind not in (282,283)})
                function_rows.append(dict(version=version, object=path.name, symbol=fn.name,
                    start=hex(begin), bytes=fn['st_size'], instructions=fn['st_size']//4,
                    indirect_calls=sum(m == 'blr' for at,m,a,line in ins),
                    named_call_relocs=len(calls), perf_event_call_relocs=named['bpf_perf_event_output'],
                    tail_call_relocs=named['bpf_tail_call'],
                    stack_accesses=sum(m.startswith(('ld','st')) and '[sp' in a for at,m,a,line in ins),
                    ordered_lse_sites=sum(m.startswith(('ldadd','ldset','ldclr')) and m.endswith(('a','l'))
                                          for at,m,a,line in ins),
                    exclusive_sites=sum(m.startswith(('ldxr','ldaxr','stxr','stlxr')) for at,m,a,line in ins),
                    referenced_symbols=','.join(data_refs)))
                if path.name == 'bpf_lxc.native.o':
                    for at,kind,t in calls:
                        sites.append(dict(version=version, symbol=fn.name, offset=hex(at-begin),
                            kind='named relocation', target=t.name))
                    for at,m,a,line in ins:
                        if m == 'blr':
                            sites.append(dict(version=version, symbol=fn.name, offset=hex(at-begin),
                                kind='register-indirect', target=a))
                    disassemblies[version, fn.name] = [line for at,m,a,line in ins]
                    if version == 'may-source-x26':
                        for i,(at,m,a,line) in enumerate(ins):
                            if m != 'blr':
                                continue
                            reg = int(a.strip()[1:])
                            definition = None
                            for at0,m0,a0,l0 in reversed(ins[:i]):
                                if m0 in ('b','bl','blr','br','ret','cbz','cbnz','tbz','tbnz') or m0.startswith('b.'):
                                    break
                                if m0.startswith(('st','cmp','cmn','tst','ccmp','prfm')):
                                    continue
                                if re.match(r'[wx]'+str(reg)+r'(?:,|$)',a0):
                                    definition = (at0,m0,a0,l0)
                                    break
                            helper = ''
                            if definition and definition[1] == 'mov':
                                imm = re.match(r'[wx]\d+, #(0x[0-9a-f]+|[0-9]+)(?:\s|$)',definition[2])
                                if imm:
                                    helper = int(imm[1],0)
                            numeric_sites.append(dict(symbol=fn.name,call_offset=hex(at-begin),
                                call=line.strip(),definition_offset=hex(definition[0]-begin) if definition else '',
                                definition=definition[3].strip() if definition else '',helper_id=helper))

manifest_rows = []
key = lambda e: (e['native_object'], e.get('symbol',''), e.get('source_map_prefix',''), e['program'])
versions = list(manifests)
sets = {v:{key(e) for e in es} for v,es in manifests.items()}
for k in sorted(set.union(*sets.values())):
    row = dict(object=k[0], symbol=k[1], source_map_prefix=k[2], program=k[3])
    for v in versions:
        row[v] = int(k in sets[v])
        matches = [r['symbol'] for r in function_rows if r['version']==v and r['object']==k[0]
                   and (r['symbol']==k[1] if k[1] else r['symbol'][:15]==k[3])]
        row[v+'_symbol_exists'] = int(bool(matches))
        row[v+'_symbol_candidates'] = ','.join(matches)
    manifest_rows.append(row)
write('objects.tsv', object_rows)
write('functions.tsv', function_rows)
write('manifest-entries.tsv', manifest_rows)
write('lxc-call-sites.tsv', sites)
write('numeric-helper-sites.tsv',numeric_sites)

# Expand the two LXC option assignments as text; do not invoke make or compile.
option_rows = []
for v, rev, name in [('run17',RECIPE,'CILIUM_AGENT_LXC_OPTIONS'),
                     ('may-source-x26',HIST,'CILIUM_MAX_LXC_OPTIONS')]:
    text = gitfile(rev,'vendor/bpf/Makefile').replace('\\\n',' ')
    definitions = dict(re.findall(r'^(\w+)\s*:=\s*(.*)$', text, re.M))
    value = definitions[name]
    while '$(' in value:
        value = re.sub(r'\$\((\w+)\)', lambda m: definitions[m[1]], value)
    for flag in value.split():
        assert flag.startswith('-D'), flag
        k, val = flag[2:].split('=',1)
        option_rows.append(dict(version=v, recipe=rev, assignment=name, define=k, value=val))
write('lxc-options.tsv', option_rows)
assignments = []
for v,rev in [('run17',RECIPE),('may-source-x26',HIST)]:
    for line in gitfile(rev,'vendor/bpf/Makefile').splitlines():
        m = re.match(r'\$\(NATIVE_OUT\)/cilium/(\S+): CILIUM_NATIVE_OPTIONS := (.*)',line)
        if m:
            assignments.append(dict(version=v,recipe=rev,object=m[1],options=m[2]))
write('object-options.tsv',assignments)


# Pair by pid/tid, preserving original program IDs and recording manifest candidates.
pending, installs, updates = {}, [], []
rx = re.compile(r'^\[.*? pid=(\d+) tid=(\d+)\] native-loader jit-info (original|native) fd=(\d+) id=(\d+) type=(\d+) name=(\S*) tag=(\S+) jited_len=(\d+) xlated_len=(\d+)')
tailrx = re.compile(r'BPF_MAP_UPDATE_ELEM prog_array name=(\S+) map_fd=(\d+) key=(\d+) prog_fd=(\d+) prog_id=(\d+) flags=(\d+) ret=(-?\d+) errno=(\d+)')
for line_no,line in enumerate(LOG.read_text().splitlines(),1):
    m = rx.match(line)
    if m:
        pid,tid,kind,fd,ident,typ,name,tag,size,xlated = m.groups()
        item = dict(pid=pid,tid=tid,fd=fd,id=int(ident),type=typ,program=name,tag=tag,
                    bytes=int(size),xlated=int(xlated),line=line_no)
        if kind == 'original':
            pending[pid,tid] = item
        else:
            original = pending.pop((pid,tid))
            candidates = [e for e in manifests['run17'] if e['program'] == name]
            row = dict(native_id=item['id'], original_id=original['id'], program=name,
                pid=pid,tid=tid,original_bytes=original['bytes'],native_bytes=item['bytes'],
                original_tag=original['tag'],original_log_line=original['line'],native_log_line=line_no,
                manifest_candidates=';'.join(':'.join(key(e)[:3]) for e in candidates))
            installs.append(row)
    m = tailrx.search(line)
    if m:
        name,fd,k,pfd,pid,flags,ret,err = m.groups()
        updates.append(dict(log_line=line_no,map=name,map_fd=fd,key=int(k),prog_fd=pfd,
                            native_id=int(pid),ret=int(ret),errno=int(err)))
byid = {r['native_id']:r for r in installs}
for row in updates:
    row['program'] = byid.get(row['native_id'],{}).get('program','')
    row['native_log_line'] = byid.get(row['native_id'],{}).get('native_log_line','')
write('installations.tsv', installs)
write('tail-updates.tsv', updates)

j = json.loads(APP.read_text())
counters, summary = [], {}
for phase in ('baseline','post_rejit'):
    es = []
    for p in j[phase]['bpf'].values():
        cnt,ns = p['run_cnt_delta'],p['run_time_ns_delta']
        counters.append(dict(phase=phase,id=p['id'],name=p['name'],type=p['type'],
            calls=cnt,time_ns=ns,ns_per_call=ns/cnt if cnt else '',included=int(cnt>=100)))
        if cnt>=100: es.append(p)
    n=sum(p['run_cnt_delta'] for p in es); t=sum(p['run_time_ns_delta'] for p in es)
    summary[phase] = dict(active=len(es),calls=n,time_ns=t,ns=t/n)
write('counters.tsv', counters)
summary.update(ratio=summary['baseline']['ns']/summary['post_rejit']['ns'],
    run=RUN, app_status=j['status'], manifest_entries={k:len(v) for k,v in manifests.items()},
    native_installations=len(installs), tail_updates=len(updates),
    inspected_head=command(['git','rev-parse','HEAD']).strip(), recipe_commit=RECIPE,
    historical_commit=HIST, newly_executed_timing_runs=0, newly_executed_verifier_loads=0)
# Prove the configuration discussion uses identical computational Cilium source.
summary['cilium_changed_paths'] = command(['git','diff','--name-only',HIST,RECIPE,'--',
                                          'vendor/bpf/cilium']).splitlines()
# Select short instruction windows around the new trace-output call.
evidence = []
for (v, fn), lines in disassemblies.items():
    if fn != 'cil_from_container':
        continue
    evidence.append('## '+v+' '+fn)
    if v == 'run17':
        for i,line in enumerate(lines):
            m = re.match(r'\s*([0-9a-f]+):',line)
            if m and int(m[1],16) == 0xde80:
                evidence += lines[max(0,i-9):i+3]
    else:
        evidence += [line for line in lines if re.search(r'\bmov\s+w\d+, #0x19\b',line)]
        evidence.append('All BLR offsets and operands are in lxc-call-sites.tsv.')
(OUT/'entry-excerpts.txt').write_text('\n'.join(evidence)+'\n')

# Record each earlier reference's retained JSON and counters, without running its workload.
historical = []
stats = ROOT / 'kprog/results/arm64-stats-20261201/stats.tsv'
record(stats)
for r in csv.DictReader(stats.open(),delimiter='\t'):
    if r['app'] != 'Cilium' or r['source'] not in ('aws-202606','qemu-20260530'):
        continue
    for run in r['run_ids'].split():
        path = ROOT / 'corpus/results' / run / 'details/apps/cilium__agent.json'
        record(path)
        app = json.loads(path.read_text())
        for phase in ('baseline','post_rejit'):
            for val in app[phase]['bpf'].values():
                n,t=val['run_cnt_delta'],val['run_time_ns_delta']
                historical.append(dict(run=run,phase=phase,id=val['id'],name=val['name'],
                    calls=n,time_ns=t,included=int(n>=100),bytes_jited=val['bytes_jited']))
write('historical-counters.tsv',historical)
for name in ('source-inputs.json','before-calls.tsv','after-calls.tsv','root-receipt.json',
             'root-after.sha256','built.sha256','link-check.tsv'):
    record(ROOT/'kprog/results/arm64-root-i-prev2-20261202'/name)
summary['prev2_workspace_root_present'] = Path('/workspaces/kprog-raw/arm64-root-i-prev2-20261202').exists()
summary['old_lxc_numeric_sites'] = len(numeric_sites)
summary['old_lxc_immediate_helper_sites'] = sum(r['helper_id'] != '' for r in numeric_sites)

write('inputs.tsv', inputs)
(OUT/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps(summary,indent=2))
for r in function_rows:
    if r['object']=='bpf_lxc.native.o' and r['symbol'] in (
        'cil_from_container','tail_handle_ipv4','tail_handle_ipv4_cont','tail_ipv4_ct_egress',
        'tail_ipv4_to_endpoint','tail_ipv4_policy'):
        print(r['version'],r['symbol'],r['bytes'],r['indirect_calls'],r['named_call_relocs'],
              r['perf_event_call_relocs'],r['stack_accesses'])
print('objects',len(object_rows),'functions',len(function_rows),'manifest keys',len(manifest_rows))
