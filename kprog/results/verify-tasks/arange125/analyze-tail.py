from pathlib import Path
import collections, datetime, gzip, hashlib, json, re
root = Path('/workspaces/kprog-raw/arange124')
out = Path('/workspaces/kprog-raw/arange125')
selected = {179224: ['R3', 'fp-320'], 179226: ['R4', 'fp-296'], 179254: ['R1'], 179255: ['R1', 'R6']}
instruction = re.compile(r'^(\d+): \([a-f0-9]{2}\) ')
token = re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
counts = collections.Counter()
raw = collections.defaultdict(collections.Counter)
normalized = collections.defaultdict(collections.Counter)
for line in gzip.open(root / 'full-state.log.gz', 'rt', errors='replace'):
    m = instruction.match(line.lstrip('\0'))
    if not m or int(m[1]) not in selected:
        continue
    number = int(m[1]); counts[number] += 1
    state = line.split(';', 1)[1].strip() if ';' in line else ''
    matches = list(token.finditer(state))
    for i, match in enumerate(matches):
        name = match[1]
        if name not in selected[number]:
            continue
        value = state[match.end():matches[i+1].start() if i+1<len(matches) else len(state)].strip()
        key = (number, name)
        raw[key][value] += 1
        # Scalar ids distinguish correlation; this view retains all intervals,
        # tnum masks, pointer types, map names and fixed offsets.
        normalized[key][re.sub(r'\bid=\d+,?', '', value)] += 1
report = {
    'source_commit': '2520eee892725bb80c75c709bfe618c9c6fe4648',
    'request': 'post-3JT6pR', 'diagnostic_only': True,
    'analysis_finished_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'capture_sha256': hashlib.sha256((root/'full-state.log.gz').read_bytes()).hexdigest(),
    'identity_normalization': 'Remove scalar id numeric fields only; retain interval, tnum, pointer type, map, fixed offset and all other fields.',
    'instructions': []}
for number, names in selected.items():
    row = {'B': number, 'visits': counts[number], 'operands': {}}
    for name in names:
        key = (number, name)
        row['operands'][name] = {
            'annotated_visits': sum(raw[key].values()), 'distinct_raw': len(raw[key]), 'distinct_without_scalar_ids': len(normalized[key]),
            'normalized_states': dict(normalized[key].most_common())}
    report['instructions'].append(row)
(out/'tail-state-analysis.json').write_text(json.dumps(report, indent=2)+'\n')
for row in report['instructions']:
    print('B', row['B'], 'visits', row['visits'], [(name, v['distinct_raw'], v['distinct_without_scalar_ids']) for name,v in row['operands'].items()])
