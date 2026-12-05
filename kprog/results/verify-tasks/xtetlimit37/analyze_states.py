import collections
import gzip
import json
import re
from pathlib import Path

ROOT = Path('/workspaces/kprog-raw/xtetlimit37')
OLD = Path('/workspaces/kprog-raw/xtetlimit36/diagnostic')
meta = json.loads((OLD / 'histogram.json').read_text())
points = {43028, 43027, 43020, 43017, 43034, 37197, 37205, 37206, 37216}
points.update(e['source'] for e in meta['control_edges'])
points.update(e['target'] for e in meta['control_edges'])
insn = re.compile(r'^(\d+): \(([0-9a-f]{2})\)')
snapshot = re.compile(r'^(?:from \d+ to (\d+):|([0-9]+):) (R\d+=.*)')
tokens = re.compile(r'(?<!\S)(R\d+(?:_w)?|fp-\d+(?:_w)?)=')

def parse(text):
    matches = list(tokens.finditer(text))
    return {m[1].removesuffix('_w'): text[m.end():matches[i+1].start() if i+1 < len(matches) else len(text)].strip()
            for i, m in enumerate(matches)}

def normalized(value):
    return re.sub(r'\bid=\d+,?', '', value)

counts = collections.Counter()
observed = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
local = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
states = collections.defaultdict(list)
edges = collections.Counter()
current = {}
resets = 0
with gzip.open(OLD / 'full-state.log.gz', 'rt', errors='replace') as stream:
    for line in stream:
        m = snapshot.match(line)
        if m:
            values = parse(m[3])
            # A frame-pointer-bearing record is a full frame snapshot. Short
            # precision records update only the explicitly printed values.
            if values.get('R10') == 'fp0':
                current = values
                resets += 1
            else:
                current.update(values)
            edge = re.match(r'^from (\d+) to (\d+):', line)
            if edge and int(edge[1]) in points and int(edge[2]) in points:
                edges[f'{edge[1]}->{edge[2]}'] += 1
            continue
        m = insn.match(line)
        if not m:
            continue
        n = int(m[1])
        updates = parse(line.partition(';')[2])
        if n in points:
            counts[n] += 1
            for key, value in current.items():
                observed[n][key][normalized(value)] += 1
            for key, value in updates.items():
                local[n][key][normalized(value)] += 1
            if len(states[n]) < 3:
                states[n].append(dict(current))
        current.update(updates)

report = {k: meta[k] for k in ['diagnostic_only', 'indexed_verdict_unchanged', 'request', 'source_commit', 'B_digest', 'processed_lines']}
report.update(parser='Full snapshots plus printed instruction updates; identity numbers normalized; before-instruction frame reconstruction',
              snapshot_resets=resets, recorded_edges=dict(edges), points={})
for n in sorted(points):
    report['points'][str(n)] = dict(
        visits=counts[n],
        reconstructed_values={k:dict(v) for k,v in observed[n].items()},
        differing_reconstructed={k:dict(v) for k,v in observed[n].items() if len(v)>1},
        local_printed_values={k:dict(v) for k,v in local[n].items()},
        sample_frames=states[n])
(ROOT / 'state-evidence.json').write_text(json.dumps(report, indent=2)+'\n')
for n in sorted(points):
    row = report['points'][str(n)]
    print(json.dumps(dict(B=n, visits=counts[n], differences={k:len(v) for k,v in row['differing_reconstructed'].items()}, local=row['local_printed_values']))[:2200])
