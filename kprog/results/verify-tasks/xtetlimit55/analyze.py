from pathlib import Path
import collections
import gzip
import importlib.util
import json
import re

ROOT = Path('/workspaces/kprog-raw/xtetlimit55')
PREVIOUS = ROOT.parent / 'xtetlimit54'
spec = importlib.util.spec_from_file_location('mapping', PREVIOUS / 'map_retained.py')
mapping = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mapping)
instruction = re.compile(r'^(\d+): \(([0-9a-f]{2})\) (.*)')
token = re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
selected = set(range(32523, 32534)) | set(range(33218, 33224))
visits = collections.Counter()
values = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
instructions = {}
total = 0
with gzip.open(PREVIOUS / 'diagnostic/full-state.log.gz', 'rt', errors='replace') as stream:
    for line in stream:
        match = instruction.match(line)
        if not match:
            continue
        total += 1
        index = int(match[1])
        if index not in selected:
            continue
        visits[index] += 1
        operation, separator, state = match[3].partition(';')
        instructions[index] = operation.strip()
        matches = list(token.finditer(state))
        for j, item in enumerate(matches):
            value = state[item.end():matches[j + 1].start() if j + 1 < len(matches) else len(state)].strip()
            value = re.sub(r'\bid=\d+,?', '', value)
            values[index][item[1]][value] += 1
rows = []
for index in sorted(selected):
    row = mapping.map_function(index)
    row.update(visits=visits[index], instruction=instructions.get(index),
               state_fields={key: dict(counter) for key, counter in values[index].items()})
    rows.append(row)
result = dict(source_commit='92dcc3c834d4920558759e2a31a57567db93ff17',
              request='post-13aOPX', diagnostic_only=True,
              capture=str(PREVIOUS / 'diagnostic/full-state.log.gz'),
              total_visits=total, records=rows,
              state_interpretation='Instruction annotations report changed fields; absent fields do not imply absent or identical complete states.')
(ROOT / 'instruction-evidence.json').write_text(json.dumps(result, indent=2) + '\n')
for row in rows:
    print(row['B'], row['visits'], row['instruction'],
          {key: len(counter) for key, counter in row['state_fields'].items()})
