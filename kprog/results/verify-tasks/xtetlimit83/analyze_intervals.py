import collections
import gzip
import hashlib
import json
import re
from pathlib import Path

ROOT = Path('/workspaces/kprog-raw/xtetlimit83')
LOG = ROOT.parent / 'xtetlimit82/diagnostic/full-state.log.gz'
TARGETS = {33808, 34258, 34259, 34260} | set(range(35872, 35901)) | {33669, 33670, 33671, 33672, 33673, 33674, 33675, 33676}
INST = re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)')
EDGE = re.compile(r'^from (\d+) to (\d+): (.*)')
TOKEN = re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
counts = collections.Counter()
instructions = {}
values = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
edges = collections.Counter()

def consume(key, state):
    tokens = list(TOKEN.finditer(state))
    for i, token in enumerate(tokens):
        value = state[token.end():tokens[i + 1].start() if i + 1 < len(tokens) else len(state)].strip()
        value = re.sub(r'\bid=\d+,?', '', value)
        values[key][token[1]][value] += 1

with gzip.open(LOG, 'rt', errors='replace') as stream:
    for line in stream:
        match = INST.match(line)
        if match and int(match[1]) in TARGETS:
            n = int(match[1])
            counts[n] += 1
            instructions.setdefault(n, line.strip().split(';')[0].strip())
            if ';' in line:
                consume(str(n), line.split(';', 1)[1].strip())
        match = EDGE.match(line)
        if match and (int(match[1]) == 35890 or int(match[2]) in {33665, 33669, 33671, 33672, 35891}):
            key = f'{match[1]}->{match[2]}'
            edges[key] += 1
            consume(key, match[3].strip())

report = {
    'request': 'post-13aOPX',
    'source_commit': '5fc9d038a101ec447fc6ee654b20b9665c11dff2',
    'diagnostic_only': True,
    'indexed_verdict_unchanged': True,
    'input': str(LOG),
    'input_sha256': hashlib.sha256(LOG.read_bytes()).hexdigest(),
    'class_definition': 'Per instruction post-state annotation strings, removing scalar id only; edge states kept separately. No inference for registers omitted by the checker.',
    'instructions': [{'B': n, 'visits': counts[n], 'instruction': instructions.get(n), 'state_classes': values[str(n)]} for n in sorted(TARGETS)],
    'edges': [{'edge': key, 'visits': count, 'state_classes': values[key]} for key, count in edges.items()],
}
(ROOT / 'interval-classes.json').write_text(json.dumps(report, indent=2) + '\n')
small = {k: v for k, v in report.items() if k not in {'instructions', 'edges'}}
for field in ['instructions', 'edges']:
    small[field] = [{k: v for k, v in row.items() if k != 'state_classes'} | {'class_counts': {k: len(v) for k, v in row['state_classes'].items()}} for row in report[field]]
(ROOT / 'interval-summary.json').write_text(json.dumps(small, indent=2) + '\n')
print(json.dumps({'instructions': len(report['instructions']), 'edges': len(report['edges']), 'output': str(ROOT / 'interval-summary.json')}))
