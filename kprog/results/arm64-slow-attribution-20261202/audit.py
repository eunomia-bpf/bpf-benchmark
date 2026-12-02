#!/usr/bin/env python3
"""Read run 17 counters, loader logs and retained arm64 P; write attribution tables."""
import collections
import csv
import hashlib
import json
import re
import subprocess
from pathlib import Path
from elftools.elf.elffile import ELFFile

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
P = ROOT / '.cache/qemu-arm64-root/artifacts/user/native-bpf/arm64'
OLD = Path('/workspaces/kprog-raw/arm64-prev-version-x26-20261201/stage')
REFERENCE = {'bcc': .971, 'cilium': 4.581, 'katran': 1.098,
             'otelcol-ebpf-profiler': 1.183, 'tetragon': 1.767}

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def write(name, rows):
    with (OUT / name).open('w') as f:
        w = csv.DictWriter(f, list(rows[0]), delimiter='\t', lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

source_rows, apps, programs, groups, workloads = [], [], [], [], []
for path in sorted((OUT / 'raw').glob('*/details/apps/*.json')):
    j = json.loads(path.read_text())
    app = j['app'].split('/')[0]
    run = path.parents[2].name
    log = path.parents[1] / 'shim-logs' / (path.stem + '.post_rejit.log')
    lines = log.read_text().splitlines()
    installs, pending = {}, {}
    rx = re.compile(r'^\[.*? pid=(\d+) tid=(\d+)\] native-loader jit-info (original|native) fd=(\d+) id=(\d+) type=(\d+) name=(\S*) tag=(\S+) jited_len=(\d+) xlated_len=(\d+)')
    for line, text in enumerate(lines, 1):
        m = rx.match(text)
        if not m:
            continue
        pid, tid, kind, fd, ident, typ, name, tag, size, xlated = m.groups()
        item = dict(id=int(ident), tag=tag, bytes=int(size), line=line)
        if kind == 'original':
            pending[pid, tid] = item
        else:
            assert int(ident) not in installs
            installs[int(ident)] = pending.pop((pid, tid))
    totals = {}
    grouped = collections.defaultdict(dict)
    for phase in ('baseline', 'post_rejit'):
        vs = list(j[phase]['bpf'].values())
        eligible = [v for v in vs if v['run_cnt_delta'] >= 100]
        time = sum(v['run_time_ns_delta'] for v in eligible)
        calls = sum(v['run_cnt_delta'] for v in eligible)
        totals[phase] = dict(programs=len(eligible), calls=calls, time=time, ns=time/calls)
        byname = collections.defaultdict(list)
        for v in vs:
            byname[v['name'], v['type']].append(v)
            n, t = v['run_cnt_delta'], v['run_time_ns_delta']
            original = installs.get(v['id'], {}) if phase == 'post_rejit' else {}
            programs.append(dict(app=app, run=run, phase=phase, id=v['id'], name=v['name'],
                type=v['type'], calls=n, time_ns=t, ns=t/n if n else '', included=int(n >= 100),
                time_pct=100*t/time if n >= 100 else '', bytes_jited=v['bytes_jited'],
                original_id=original.get('id', ''), original_tag=original.get('tag', ''),
                post_original_bytes=original.get('bytes', ''), post_original_log_line=original.get('line', '')))
        for key, values in byname.items():
            es = [v for v in values if v['run_cnt_delta'] >= 100]
            n = sum(v['run_cnt_delta'] for v in es)
            t = sum(v['run_time_ns_delta'] for v in es)
            grouped[key][phase] = dict(instances=len(values), eligible=len(es), calls=n, time_ns=t, ns=t/n if n else '')
        def leaves(w):
            if 'components' in w:
                for component in w['components']:
                    yield from leaves(component)
            else:
                yield w
        for i, w in enumerate((c for w in j[phase]['workloads'] for c in leaves(w)), 1):
            workloads.append(dict(app=app, run=run, phase=phase, sample=i,
                command=json.dumps(w.get('command')), duration_s=w.get('duration_s', ''),
                returncode=w.get('returncode', ''), config=json.dumps(w.get('config'))))
    for (name, typ), values in sorted(grouped.items()):
        row = dict(app=app, run=run, name=name, type=typ)
        for phase in ('baseline', 'post_rejit'):
            for key in ('instances', 'eligible', 'calls', 'time_ns', 'ns'):
                row[phase+'_'+key] = values.get(phase, {}).get(key, '')
        a, b = row['baseline_ns'], row['post_rejit_ns']
        row['native_minus_ebpf_ns'] = b-a if a != '' and b != '' else ''
        groups.append(row)
    a, b = totals['baseline'], totals['post_rejit']
    apps.append(dict(app=app, run=run, status=j['status'], error=j['error'],
        ebpf_ns=a['ns'], native_ns=b['ns'], ratio=a['ns']/b['ns'], reference=REFERENCE[app],
        ebpf_programs=a['programs'], native_programs=b['programs'],
        ebpf_calls=a['calls'], native_calls=b['calls'],
        native_installs=len(installs), native_replacements=sum('native-loader replaced prog=' in l for l in lines),
        load_errors=sum('native-loader failed' in l for l in lines)))
    for p in (path, log):
        source_rows.append(dict(path=str(p.relative_to(ROOT)), bytes=p.stat().st_size, sha256=sha(p)))
assert len(apps) == 5
write('apps.tsv', apps)
write('programs.tsv', programs)
write('groups.tsv', groups)
write('workloads.tsv', workloads)
bcc_groups = [r for r in groups if r['app'] == 'bcc' and r['baseline_calls'] and r['post_rejit_calls']]
baseline_calls = sum(r['baseline_calls'] for r in bcc_groups)
native_calls = sum(r['post_rejit_calls'] for r in bcc_groups)
decomposition = []
for r in bcc_groups:
    before, after = r['baseline_calls']/baseline_calls, r['post_rejit_calls']/native_calls
    decomposition.append(dict(program_group=r['name'], baseline_weight=before, native_weight=after,
        within_group_ns=after*(r['post_rejit_ns']-r['baseline_ns']),
        call_mix_ns=(after-before)*r['baseline_ns']))
write('bcc-counter-decomposition.tsv', decomposition)
write('sources.tsv', source_rows)

receipt = json.loads((ROOT / 'kprog/results/bench-path-diff-20261201/root-i-build/result.json').read_text())
objects = []
for app in REFERENCE:
    for path in sorted((P / app).glob('*')):
        if not path.is_file():
            continue
        key = app + '/' + path.name
        digest = sha(path)
        assert digest == receipt['native_p_hashes'][key], (key, digest)
        objects.append(dict(app=app, object=path.name, sha256=digest, root_i_equal=True))
write('objects.tsv', objects)

selected = [('bcc', 'syscount.native.o', 'sys_enter'),
    ('bcc', 'syscount.native.o', 'sys_exit'),
    ('bcc', 'vfsstat.native.o', 'fentry_vfs_open'),
    ('bcc', 'runqlat.native.o', 'sched_switch'),
    ('cilium', 'bpf_lxc.native.o', 'cil_from_container'),
    ('cilium', 'bpf_lxc.native.o', 'tail_ipv4_ct_egress'),
    ('cilium', 'bpf_lxc.native.o', 'tail_ipv4_policy'),
    ('katran', 'balancer.native.o', 'balancer_ingress'),
    ('otelcol-ebpf-profiler', 'otelcol-ebpf-profiler.native.o', 'native_tracer_entry'),
    ('tetragon', 'bpf_generic_tracepoint_v61.native.o', 'generic_tracepoint_event'),
    ('tetragon', 'bpf_generic_tracepoint_v61.native.o', 'generic_tracepoint_filter'),
    ('tetragon', 'bpf_generic_kprobe_v61.native.o', 'generic_kprobe_process_filter')]
code_rows, reloc_rows = [], []
disdir = OUT / 'disassembly'
disdir.mkdir(exist_ok=True)
for app, obj, name in selected:
    for version, root in [('run17', P), ('may-source', OLD)]:
        path = root / app / obj
        with path.open('rb') as f:
            elf = ELFFile(f)
            syms = elf.get_section_by_name('.symtab')
            matches = [s for s in syms.iter_symbols() if s.name == name and isinstance(s['st_shndx'], int)]
            if not matches:
                continue
            assert len(matches) == 1
            s = matches[0]
            sec = elf.get_section(s['st_shndx'])
            start, end = s['st_value'], s['st_value'] + s['st_size']
            at = start - sec['sh_addr']
            code = sec.data()[at:at+s['st_size']]
            calls = collections.Counter()
            for rs in elf.iter_sections():
                if rs['sh_type'] != 'SHT_RELA' or rs['sh_info'] != s['st_shndx']:
                    continue
                symbols = elf.get_section(rs['sh_link'])
                for reloc in rs.iter_relocations():
                    if start <= reloc['r_offset'] < end and reloc['r_info_type'] in (282, 283):
                        target = symbols.get_symbol(reloc['r_info_sym'])
                        kind = 'local' if isinstance(target['st_shndx'], int) else 'external'
                        calls[kind] += 1
                        reloc_rows.append(dict(app=app, version=version, object=obj, symbol=name,
                            offset=hex(reloc['r_offset']-start), target=target.name,
                            classification=kind, reloc_type=reloc['r_info_type']))
        dis = subprocess.check_output(['llvm-objdump-18', '-dr', '--mattr=+lse', '--no-show-raw-insn',
              '--disassemble-symbols='+name, str(path)], text=True)
        dest = disdir / f'{app}-{name}-{version}.txt'
        dest.write_text(dis)
        instructions = [m.groups() for l in dis.splitlines()
                        if (m := re.match(r'\s*[0-9a-f]+:\s+([a-z][a-z0-9.]*)\s*(.*)', l))]
        mn = collections.Counter(m for m, args in instructions)
        code_rows.append(dict(app=app, version=version, object=obj, symbol=name,
            symbol_bytes=len(code), instructions=len(code)//4, object_sha256=sha(path),
            symbol_sha256=hashlib.sha256(code).hexdigest(), local_call_relocs=calls['local'],
            external_call_relocs=calls['external'], indirect_calls=mn['blr'],
            lse_sites=sum(n for m,n in mn.items() if m.startswith(('ldadd','stadd','ldset','stset','ldclr','stclr'))),
            ordered_lse_sites=sum(n for m,n in mn.items() if m.startswith(('ldadd','ldset','ldclr')) and m.endswith(('a','l'))),
            exclusive_sites=sum(n for m,n in mn.items() if m.startswith(('ldxr','ldaxr','stxr','stlxr'))),
            stack_accesses=sum('[sp' in args for m,args in instructions if m.startswith(('ld','st'))),
            disassembly=str(dest.relative_to(OUT))))
write('hot-code.tsv', code_rows)
write('hot-relocations.tsv', reloc_rows)
print('raw sources:', len(source_rows), 'program counter rows:', len(programs), 'objects:', len(objects),
      'function versions:', len(code_rows))
for row in apps:
    print(row['app'], '%.6f / %.6f ns; %.6fx; programs %d / %d; installs %d; errors %d' %
          (row['ebpf_ns'], row['native_ns'], row['ratio'], row['ebpf_programs'], row['native_programs'], row['native_installs'], row['load_errors']))
