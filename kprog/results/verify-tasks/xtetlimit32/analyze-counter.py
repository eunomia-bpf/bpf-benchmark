import collections
import gzip
import json
import re
from pathlib import Path

RAW = Path('/workspaces/kprog-raw/xtetlimit32')
LOG = Path('/workspaces/kprog-raw/xtetlimit31/diagnostic/full-state.log.gz')
SELECTED = re.compile(r'^(27992|28939|28940|28941|28942|28943|28944|28945): \([a-f0-9]{2}\) ')
EXACT = re.compile(r'\b(R[0-9]+(?:_w)?)=(0x[0-9a-f]+|[0-9]+)(?=\s|$)')
visits = collections.Counter()
values = collections.defaultdict(list)
instructions = {}
equal = 0
lines = 0
with gzip.open(LOG, 'rt', errors='replace') as stream:
    for line in stream:
        lines += 1
        match = SELECTED.match(line)
        if not match:
            continue
        b = int(match[1])
        visits[b] += 1
        instructions.setdefault(b, line.split(';')[0].strip())
        state = line.split(';', 1)[1] if ';' in line else ''
        registers = {key: int(value, 0) for key, value in EXACT.findall(state)}
        for key, value in registers.items():
            values[b, key].append(value)
        if b == 28939 and 'R3' in registers and registers.get('R8') == registers['R3']:
            equal += 1
report = dict(diagnostic_only=True,
              source_commit='3555516932cae943a721ea6e3e286a7f9d9db7e4',
              log=str(LOG), lines_scanned=lines, visits=dict(visits),
              instructions=instructions, B28939_R3_equals_R8_visits=equal, values={})
for (b, key), items in values.items():
    report['values'][f'B{b}:{key}'] = dict(
        observations=len(items), distinct=len(set(items)), first=items[0], last=items[-1],
        min=min(items), max=max(items),
        adjacent_decrements_by_one=sum(a - z == 1 for a, z in zip(items, items[1:])))
(RAW / 'counter-analysis.json').write_text(json.dumps(report, indent=2) + '\n')
print('instruction visits', sum(visits.values()), 'equal counter copies', equal)
print('counter', json.dumps(report['values']['B28939:R8'], sort_keys=True))
