from pathlib import Path
import collections, gzip, json, re
R = Path(__file__).resolve().parent
ROOT = Path('/workspaces/kprog-raw')
POINTS = {
    107: [17504, 17519, 18136, 18140, 18165, 18166, 18167, 18168, 18169, 18171, 18173, 18174],
    112: [17343, 17949, 17950, 17960, 17961, 17962, 17964, 17966],
}
reports = {}
for task, points in POINTS.items():
    counts = collections.Counter()
    values = collections.defaultdict(collections.Counter)
    instructions = {}
    pattern = re.compile(r'^(\d+): \(')
    token = re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
    with gzip.open(ROOT / f'aframe{task}/diagnostic/full-state.log.gz', 'rt', errors='replace') as stream:
        for line in stream:
            match = pattern.match(line)
            if not match or int(match[1]) not in points:
                continue
            index = int(match[1])
            counts[index] += 1
            instructions.setdefault(index, line.split(';')[0].strip())
            state = line.split(';', 1)[1] if ';' in line else ''
            tokens = list(token.finditer(state))
            for j, item in enumerate(tokens):
                end = tokens[j+1].start() if j+1 < len(tokens) else len(state)
                value = state[item.end():end].strip()
                value = re.sub(r' refs=\d+', '', re.sub(r'id=\d+,?', '', value))
                values[index, item[1]][value] += 1
    reports[str(task)] = [
        {'B': index, 'visits': counts[index], 'instruction': instructions.get(index),
         'normalized_registers': {
             register: {'distinct': len(v), 'first_values': list(v)[:3], 'last_values': list(v)[-3:]}
             for (i, register), v in values.items() if i == index}}
        for index in points]
(R / 'full-dimension-comparison.json').write_text(json.dumps(reports, indent=2) + '\n')
for task, rows in reports.items():
    print(task, [(x['B'], x['visits'], {k: v['distinct'] for k, v in x['normalized_registers'].items()}) for x in rows])
