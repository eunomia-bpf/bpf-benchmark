from pathlib import Path
import collections, gzip, hashlib, json, os, re, shutil, signal, tarfile, time

R = Path('/workspaces/kprog-raw/agenerr112')
A = R / 'agenerr112-diagnostic-result.tar.gz'
deadline = time.monotonic() + 3600
while not A.exists():
    if time.monotonic() > deadline:
        raise TimeoutError('Diagnostic archive not received within one hour')
    time.sleep(10)
D = R / 'diagnostic'
D.mkdir(exist_ok=True)
with tarfile.open(A) as archive:
    for member in archive:
        assert member.isfile() and '/' not in member.name
        assert member.name not in ('.', '..')
        with archive.extractfile(member) as src, (D / member.name).open('wb') as dst:
            shutil.copyfileobj(src, dst)
identity = json.loads((D / 'identity.json').read_text())
assert identity['source_commit'] == 'e423aa906b3ce2c2d47af569f6e58f40fd72100b'
assert identity['Image_sha256'] == '0977c4b227eaacd85b5a1b58f7eb586d2858670210a1485831e374e806887265'
assert identity['verify_b_sha256'] == '3f6f5697d60044a7aeefc7112d588ad3683fb0194050c7e54616c12ef18c7b8c'
boundaries = [23980, 24080, 24084, 35067]
states = {n: [] for n in boundaries}
tokens = re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
with gzip.open(D / 'full-state.log.gz', 'rt', errors='replace') as stream:
    for line in stream:
        head, sep, rest = line.partition(': ')
        if not sep or not head.isdigit() or int(head) not in states:
            continue
        if rest.lstrip().startswith('('):
            continue
        line = re.sub(r'(ref_id|ref_obj_id|id|refs)=\d+', r'\1=#', line.strip())
        fields = list(tokens.finditer(line))
        if not fields:
            continue
        states[int(head)].append({m[1]: line[m.end():fields[i+1].start() if i+1 < len(fields) else len(line)].strip()
                                  for i, m in enumerate(fields)})
entries = []
for n, rows in states.items():
    classes = {tuple(sorted(row.items())) for row in rows}
    values = collections.defaultdict(set)
    for row in rows:
        for field, value in row.items():
            values[field].add(value)
    entries.append(dict(B=n, captured_records=len(rows), captured_classes=len(classes),
                        differing_fields={k: sorted(v) for k, v in values.items() if len(v)>1}))
histogram = json.loads((D / 'histogram.json').read_text())
summary = dict(diagnostic_only=True, indexed_verdict_unchanged=True, identity=identity,
               captured_instruction_visits=histogram['captured_instruction_visits'],
               distinct_instructions=histogram['distinct_instructions'], entries=entries,
               top=[dict(B=x['B'], visits=x['visits'], differing_fields=list(x['differing']))
                    for x in histogram['top'][:12]])
(R / 'analysis-summary.json').write_text(json.dumps(summary, indent=2)+'\n')
(R / 'collect.done').write_text('complete\n')
pid = int((R / 'server.pid').read_text())
cmdline = Path('/proc') / str(pid) / 'cmdline'
if cmdline.exists() and str(R / 'server.py').encode() in cmdline.read_bytes():
    os.kill(pid, signal.SIGTERM)
print(json.dumps(dict(captured_instruction_visits=summary['captured_instruction_visits'],
                     entries=[{k: v for k, v in row.items() if k!='differing_fields'} for row in entries])), flush=True)
