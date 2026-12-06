from pathlib import Path
import bisect, collections, gzip, json, re

ROOT = Path('/workspaces/kprog-raw/agenerr118')
OLD = Path('/workspaces/kprog-raw/agenerr117')
mapping = json.loads((OLD/'B-source-map.json').read_text())['kprobe/trusted']
indices = [row['B'] for row in mapping]
targets = set(range(21808,21823)) | set(range(20280,20296))
visits = collections.Counter()
states = {n: collections.Counter() for n in targets}
fields = {n: collections.defaultdict(collections.Counter) for n in targets}
instructions = {}
pat = re.compile(r'^(\d+): \([a-f0-9]{2}\)')
tokens = re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
with gzip.open(OLD/'diagnostic/full-state.log.gz', 'rt', errors='replace') as stream:
    for line in stream:
        match = pat.match(line)
        if not match:
            continue
        n = int(match[1])
        visits[n] += 1
        if n not in targets:
            continue
        instruction, _, state = line.partition(';')
        instructions[n] = instruction.strip()
        state = re.sub(r'\brefs=\d+\b', 'refs=<id>', state.strip())
        if not state:
            continue
        states[n][state] += 1
        matches = list(tokens.finditer(state))
        for i, token in enumerate(matches):
            end = matches[i+1].start() if i+1 < len(matches) else len(state)
            fields[n][token[1]][state[token.end():end].strip()] += 1
report = {'source_commit': '9b12dc6811a4cb67997ea34157272e0c9279b338',
          'diagnostic_only': True, 'visits': sum(visits.values()),
          'distinct_instructions': len(visits), 'instructions': []}
for n in sorted(targets):
    source = mapping[bisect.bisect_right(indices, n)-1]
    values = {key: dict(value) for key,value in fields[n].items()}
    report['instructions'].append(dict(B=n, visits=visits[n],
        instruction=instructions.get(n), source=source,
        state_classes=len(states[n]), annotated_visits=sum(states[n].values()), fields=values))
(ROOT/'instruction-evidence.json').write_text(json.dumps(report, indent=2)+'\n')
for n in [20280,20284,20285,21808,21814,21815,21816,21822]:
    row = next(r for r in report['instructions'] if r['B']==n)
    print('B', n, 'visits', row['visits'], 'classes', row['state_classes'],
          'field_classes', {k:len(v) for k,v in row['fields'].items()})
