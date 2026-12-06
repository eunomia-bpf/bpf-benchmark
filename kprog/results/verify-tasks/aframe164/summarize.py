from pathlib import Path
import collections, csv, datetime, json, re, shutil, struct, subprocess
from elftools.elf.elffile import ELFFile

ROOT = Path('/workspaces/kprog-raw/aframe164')
PREV = Path('/workspaces/kprog-raw/aframe161')
DEST = Path('/workspaces/repository/kprog/results/verify-tasks/aframe164')
DEST.mkdir(parents=True, exist_ok=True)
before = json.loads((PREV / 'before.json').read_text())
records = json.loads((PREV / 'records.json').read_text())
jobs = json.loads((PREV / 'jobs.json').read_text())
now = datetime.datetime.now(datetime.timezone.utc).isoformat()
source = (PREV / 'source-commit.txt').read_text().strip()
verify = (PREV / 'verify-commit.txt').read_text().strip()
rows = {k: v.split('\t') for k, v in before['requests'].items()}
prior_records = json.loads(Path('/workspaces/repository/kprog/results/verify-tasks/aframe162/records-snapshot.json').read_text())
actual = [v for v in records.values() if v.get('mode') == 'one-changed-B-load']
logs = list(dict.fromkeys(v['log'] for v in actual))
p = subprocess.run(['python3', '/workspaces/.agent-state/kprog-lanes/coordinator/tools/vlog.py', *logs],
                   capture_output=True, text=True, stdin=subprocess.DEVNULL, check=True)
(DEST / 'vlog.tsv').write_text(p.stdout)
summaries = {}
for line in p.stdout.splitlines():
    fields = line.split('\t')
    summaries[fields[0]] = dict(verdict=fields[1], B=fields[2], message=fields[3],
                              processed=fields[4].removeprefix('processed='),
                              stack=fields[5].removeprefix('stack='))

def mapping(path, index):
    if index == 'B-':
        return dict(P=None, reason='accepted')
    insn = int(index[1:])
    with Path(path).open('rb') as f:
        elf = ELFFile(f)
        sections = [s for s in elf.iter_sections() if s['sh_flags'] & 4 and s['sh_size']]
        entry = next(s for s in sections if s.name != '.text')
        if insn * 8 < entry['sh_size']:
            section, offset = entry.name, insn * 8
        else:
            section, offset = '.text', insn * 8 - entry['sh_size']
        bt = elf.get_section_by_name('.BTF').data()
        h = struct.unpack_from('<HBBIIIII', bt)
        strings = bt[h[3] + h[6]:h[3] + h[6] + h[7]]
        def string(off):
            return strings[off:strings.index(b'\0', off)].decode(errors='replace')
        ext = elf.get_section_by_name('.BTF.ext').data()
        h = struct.unpack_from('<HBBIIIIIII', ext)
        data = ext[h[3] + h[6]:h[3] + h[6] + h[7]]
        size = struct.unpack_from('<I', data)[0]
        pos, candidates = 4, []
        while pos < len(data):
            name, count = struct.unpack_from('<II', data, pos)
            pos += 8
            for _ in range(count):
                at, filename, line, col = struct.unpack_from('<IIII', data, pos)
                pos += size
                if string(name) == section and at <= offset:
                    candidates.append(dict(offset=at, file=string(filename),
                                           code=string(line), line=col >> 10))
        if not candidates:
            return dict(P=None, section=section, reason='no preceding BTF line')
        exact = max(candidates, key=lambda v: v['offset'])
        native_lines = [v for v in candidates if v['file'].endswith('trusted_arm64.bpf.c')]
        chosen = max(native_lines, key=lambda v: v['offset']) if native_lines else exact
        labels = []
        for cu in elf.get_dwarf_info().iter_CUs():
            for die in cu.iter_DIEs():
                if die.tag != 'DW_TAG_label':
                    continue
                a = die.attributes
                name = a.get('DW_AT_name')
                line = a.get('DW_AT_decl_line')
                if name and line and name.value.startswith(b'arm64_l_'):
                    labels.append((line.value, name.value.decode()))
        preceding = [x for x in labels if x[0] <= chosen['line']]
        label = max(preceding) if preceding else None
        return dict(P='0x' + label[1].removeprefix('arm64_l_') if label else None,
                    section=section, section_instruction=offset // 8,
                    BTF=exact, native_BTF=chosen,
                    label_line=label[0] if label else None,
                    line_distance=chosen['line'] - label[0] if label else None,
                    method='BTF instruction source line followed by preceding DWARF native label')

evidence = []
actual_by_log = {v['log']: v for v in actual}
for key, rec in records.items():
    if rec.get('status') not in ('accepted', 'refused'):
        continue
    log = rec.get('log')
    if log not in summaries:
        continue
    v = summaries[log]
    item = dict(request=key, post=rows[key][2], application=rows[key][1],
                entry=rows[key][3], source_commit=source, verify_commit=verify,
                B=rec.get('B'), B_sha256=rec.get('B_sha256'), comparison=rec.get('comparison'),
                mode=rec.get('mode'), log=log, status=rec['status'], summary=v,
                actual_load_request=actual_by_log[log]['request'])
    item['mapping'] = mapping(rec['B'], v['B'])
    if item['status'] == 'refused' and item['mapping']['P']:
        at = int(item['mapping']['P'], 16)
        proof = Path(rec['B']).with_name('trusted_arm64.proof.o')
        disassembly = subprocess.run(['/usr/bin/llvm-objdump-18', '-d',
            '--start-address=' + hex(at), '--stop-address=' + hex(at + 4), str(proof)],
            capture_output=True, text=True, stdin=subprocess.DEVNULL, check=True)
        item['mapping']['native_instruction'] = [s.strip() for s in disassembly.stdout.splitlines()
                                                if re.match(r'\s*[0-9a-f]+:', s)]
        item['mapping']['native_proof'] = str(proof)
    item['next_line'] = ('arange' if item['application'] == 'tetragon' and key not in prior_records else 'atetframe' if item['application'] == 'tetragon' else
                         'agenerr' if item['post'] == 'post-xKDiTz' else 'arange')
    if item['status'] == 'accepted':
        item['next_line'] = 'complete'
    evidence.append(item)
(DEST / 'instruction-evidence.json').write_text(json.dumps(evidence, indent=2) + '\n')

initial = set(before['retained_acceptances'])
after = initial | {k for k, v in records.items() if v.get('status') == 'accepted'}
index_rows = list(csv.DictReader(open('/workspaces/repository/kprog/results/verify-tasks/aframe162/request-sets.tsv'), delimiter='\t'))
indexed = {x['request'] for x in index_rows if x['in_index325'] == '1'}
counts = []
for app in sorted({r[1] for r in rows.values()}):
    keys = {k for k, r in rows.items() if r[1] == app}
    counts.append(dict(application=app, before_accepted=len(keys & initial),
                       after_accepted=len(keys & after), manifest_total=len(keys),
                       indexed_total=len(keys & indexed), manifest_only=len(keys - indexed)))
counts.append(dict(application='all', before_accepted=len(initial), after_accepted=len(after),
                   manifest_total=len(rows), indexed_total=len(indexed), manifest_only=len(set(rows)-indexed)))
with (DEST / 'counts.tsv').open('w') as f:
    w = csv.DictWriter(f, fieldnames=list(counts[0]), delimiter='\t')
    w.writeheader(); w.writerows(counts)
with (DEST / 'request-sets.tsv').open('w') as f:
    w = csv.writer(f, delimiter='\t')
    w.writerow(['request', 'application', 'entry', 'in_manifest349', 'in_index325', 'before_accepted', 'after_accepted', 'source_object_exists'])
    for key, row in sorted(rows.items()):
        w.writerow([key, row[1], row[3], 1, int(key in indexed), int(key in initial), int(key in after), int(Path(row[4]).exists())])
with (DEST / 'first-refusals.tsv').open('w') as f:
    w = csv.writer(f, delimiter='\t')
    w.writerow(['request', 'application', 'status', 'B_instruction', 'P', 'processed', 'next_line', 'mode', 'actual_load_request', 'message', 'log'])
    for x in evidence:
        w.writerow([x['request'], x['application'], x['status'], x['summary']['B'], x['mapping']['P'],
                    x['summary']['processed'], x['next_line'], x['mode'], x['actual_load_request'], x['summary']['message'], x['log']])
for name, obj in [('records-snapshot.json', records), ('jobs-snapshot.json', jobs), ('before.json', before)]:
    (DEST / name).write_text(json.dumps(obj, indent=2) + '\n')
shutil.copy2(__file__, DEST / 'summarize.py')
(ROOT / 'snapshot.json').write_text(json.dumps(dict(time=now, source=source, verify=verify,
    actual_loads=len(actual), generated_records=len(records), states=dict(collections.Counter(v.get('status') for v in records.values())),
    modes=dict(collections.Counter(v.get('mode') for v in records.values())), counts=counts), indent=2) + '\n')
shutil.copy2(ROOT / 'snapshot.json', DEST / 'snapshot.json')
print('Snapshot', now, 'records', len(records), 'actual loads', len(actual), 'accepted', len(after), '/', len(rows))
print('Mapped refusals', sum(x['status']=='refused' and bool(x['mapping']['P']) for x in evidence),
      '/', sum(x['status']=='refused' for x in evidence))

prior_dir = Path('/workspaces/repository/kprog/results/verify-tasks/aframe162')
prior = json.loads((prior_dir / 'records-snapshot.json').read_text())
pending = set(json.loads((prior_dir / 'pending-requests.json').read_text()))
new = {k: v for k, v in records.items() if k not in prior}
assert set(new) == pending
assert len(records) == len(before['selected']) == 66
assert all(j['collected'] for j in jobs)
assert (PREV / 'driver.done').read_text().strip() == 'complete'
assert len(indexed) == 325
assert len(initial) == 259 and len(after) == 260
assert len(evidence) == 42 and sum(x['status'] == 'refused' for x in evidence) == 41
assert all(x['mapping']['P'] for x in evidence if x['status'] == 'refused')
for k, v in prior.items():
    assert records[k] == v, k
incomplete = {k: v for k, v in new.items() if v['status'] == 'generation-incomplete'}
with (DEST / 'new-first-refusals.tsv').open('w') as f:
    w = csv.writer(f, delimiter='\t')
    w.writerow(['request', 'application', 'B_instruction', 'P', 'processed', 'next_line', 'mode', 'actual_load_request', 'message', 'log'])
    for x in evidence:
        if x['request'] in new:
            w.writerow([x['request'], x['application'], x['summary']['B'], x['mapping']['P'], x['summary']['processed'], x['next_line'], x['mode'], x['actual_load_request'], x['summary']['message'], x['log']])
with (DEST / 'generation-incomplete.tsv').open('w') as f:
    w = csv.writer(f, delimiter='\t')
    w.writerow(['request', 'application', 'previous_B', 'previous_verdict', 'generation_exit', 'gen_json_exists', 'B_exists', 'next_step'])
    for k in sorted(incomplete):
        g = PREV / 'gen' / k
        w.writerow([k, rows[k][1], before['previous'][k]['object'], before['previous'][k].get('verdict', 'refused'), 124, int((g/'gen.json').exists()), int((g/'trusted_arm64.bpf.o').exists()), 'continue unfinished generation at pinned source; compare and claim only completed B'])
for name in ['source-commit.txt', 'verify-commit.txt', 'generate.rc', 'driver.done', 'driver.log', 'generate.log', 'worktree-removed.txt']:
    shutil.copy2(PREV / name, DEST / name)
(DEST / 'delta-records.json').write_text(json.dumps(new, indent=2) + '\n')
(DEST / 'generation-incomplete.json').write_text(json.dumps(sorted(incomplete), indent=2) + '\n')
new_evidence = [x for x in evidence if x['request'] in new]
new_loads = [x for x in new_evidence if x['mode'] == 'one-changed-B-load']
new_logs = [x['log'] for x in new_loads]
p = subprocess.run(['python3', '/workspaces/.agent-state/kprog-lanes/coordinator/tools/vlog.py', *new_logs], capture_output=True, text=True, stdin=subprocess.DEVNULL, check=True)
(DEST / 'new-vlog.tsv').write_text(p.stdout)
for x in new_loads:
    print(x['post'], x['status'], x['summary']['B'], 'processed=' + x['summary']['processed'])
print('Delta', len(new), 'verdicts', len(new_evidence), 'first loads', len(new_loads), 'incomplete', len(incomplete))
