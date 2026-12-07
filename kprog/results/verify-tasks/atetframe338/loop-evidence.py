from pathlib import Path
from collections import Counter, defaultdict
import gzip, json, re, runpy
R = Path('/workspaces/kprog-raw/atetframe338')
d = runpy.run_path(str(R / 'frame.py'))
local_logs=list((R / 'results' / 'atetframe338-001').glob('*.log.gz'))
log = local_logs[0] if local_logs else Path(json.loads((R/'candidate-comparisons.json').read_text())[0]['retained']['log'])
visits = Counter()
with gzip.open(log, 'rt', errors='replace') as f:
    for line in f:
        m = re.match('^(\\d+): \\(', line)
        if m:
            visits[int(m[1])] += 1
top = visits.most_common(15)
rows = []
mapping = json.loads((R / 'source-pc-map.json').read_text()) if (R / 'source-pc-map.json').exists() else {}
for b, n in top:
    item = d['access'](b)
    item['visits'] = n
    src = item.get('source')
    if src and src['file'] == mapping.get('source_file'):
        label = next((x for x in reversed(mapping['labels']) if x['line'] <= src['line']), None)
        if label:
            item['P'] = label['P']
    rows.append(item)
fields = defaultdict(lambda: defaultdict(set))
with gzip.open(log, 'rt', errors='replace') as f:
    for line in f:
        m = re.match('^(\\d+): \\(', line)
        if not m or int(m[1]) not in dict(top) or ';' not in line:
            continue
        b = int(m[1])
        state = line.split(';', 1)[1]
        matches = list(re.finditer('(R\\d+(?:_[A-Z]+)?|fp-\\d+)=', state))
        for i, x in enumerate(matches):
            end = matches[i + 1].start() if i + 1 < len(matches) else len(state)
            fields[b][x[1]].add(state[x.end():end].strip())
evidence = dict(request='post-BZEDvA', source_commit=(R / 'source-commit.txt').read_text().strip(), most_visited=rows, instruction_records=sum(visits.values()), scope='Observed fields in the retained standard checker log.', per_instruction_differing_fields={str(b): {k: dict(distinct=len(v), examples=sorted(v)[:4]) for k, v in fs.items() if len(v) > 1} for b, fs in fields.items()})
backward = []
for b, n in visits.items():
    op, regs, off, imm = d['ins'][b]
    if op & 7 in (5, 6) and op & 240 not in (128, 144) and (off < 0):
        target = b + 1 + off
        if 0 <= target < b:
            item = d['access'](b)
            item.update(visits=n, target=target, target_visits=visits[target])
            src = item.get('source')
            if src and src['file'] == mapping.get('source_file'):
                label = next((x for x in reversed(mapping['labels']) if x['line'] <= src['line']), None)
                if label:
                    item['P'] = label['P']
            item['stack_loads'] = [d['access'](j) for j in range(target, b + 1) if d['ins'][j][0] & 7 == 1 and d['ins'][j][1] >> 4 == 10]
            backward.append(item)
evidence['backward_loops'] = sorted(backward, key=lambda x: (x['target_visits'], x['visits']), reverse=True)[:10]
(R / 'candidate-loop-evidence.json').write_text(json.dumps(evidence, indent=2) + '\n')
print('Recorded', len(rows), 'most-visited instruction mappings')
