"""Apply certified local edge contradictions to batches of scalar definitions.

A two-edge source contradiction removes one transition in the directed edge
graph. This remembers the previous CFG edge exactly, including loop visits.
Longer certificates remain recorded without being approximated as local facts.
"""
from collections import Counter
from pathlib import Path
import hashlib
import json
import re

raw = Path('/workspaces/kprog-raw/xlsframe57')
source = Path('/var/tmp/kprog-tmp/xlsframe51/ir.json')
s = json.loads(source.read_text())
g = json.loads(Path('/workspaces/kprog-raw/xlsframe50/joint-refined.json').read_text())
cases = json.loads((raw/'scalar-batches.json').read_text())['routes']
checks = json.loads((raw/'union-replay.single-checks.json').read_text())
replay = json.loads((raw/'union-replay.json').read_text())
components = json.loads(Path('/workspaces/kprog-raw/xlsframe56/cfg-components.json').read_text())
sha = hashlib.sha256(source.read_bytes()).hexdigest()
assert sha == checks['source_sha256'] == replay['source_sha256'] == g['source_sha256'] == components['source_sha256']
succ = {None if b == 'null' else int(b):
        {int(t) for line in lines for t in re.findall(r'label %(\d+)', line)}
        for b, lines in s['blocks'].items()}
assert components['sizes'][components['component']['60811']] == 1 and 60811 not in succ[60811]
certificates = checks['certificates'] + replay['correlated']
single = set()
pairs = set()
facts = []
for certificate in certificates:
    edges = [tuple(e) for e in certificate['edges']]
    for p, b in edges:
        assert b in succ[p]
    if len(edges) == 1:
        single.add(edges[0])
        facts.append(dict(kind='one forbidden edge', certificate=certificate))
    elif len(edges) == 2:
        a, b = edges
        if b[1] == a[0]:
            a, b = b, a
        if a[1] == b[0]:
            pairs.add((a[0], a[1], b[1]))
            facts.append(dict(kind='two consecutive forbidden edges', certificate=certificate))

leaves = [n for n in g['roots'][1]['leaves'] if n['kind'] == 'scalar obligation']
groups = {}
for n in leaves:
    definition = s['defs'].get(n['payload'])
    block = definition['block'] if definition else None
    groups.setdefault(block, []).append(n['node'])
surviving = {b: [] for b in groups}
summaries = []
for case in cases:
    incoming = {int(b): p for b, p in case['restricted_incoming'].items()}
    assert all(components['sizes'][components['component'][str(b)]] == 1 and b not in succ[b] for b in incoming)
    start = ('entry', None)
    todo = [start]
    seen = set()
    reverse = {}
    while todo:
        previous, current = state = todo.pop()
        if state in seen:
            continue
        seen.add(state)
        if current == 60811:
            continue
        for target in succ[current]:
            if target in incoming and incoming[target] != current:
                continue
            if (current, target) in single or (previous, current, target) in pairs:
                continue
            child = (current, target)
            reverse.setdefault(child, set()).add(state)
            todo.append(child)
    back = set()
    todo = [state for state in seen if state[1] == 60811]
    while todo:
        state = todo.pop()
        if state in back:
            continue
        back.add(state)
        todo.extend(reverse.get(state, set())-back)
    blocks = {state[1] for state in seen & back}
    for b in groups:
        if b in blocks:
            surviving[b].append(case['route'])
    summaries.append(dict(route=case['route'], C_value=case['value'],
                          reached_edge_states=len(seen), live_edge_states=len(back),
                          excluded_definition_blocks=sorted(set(groups)-blocks, key=str)))
closed = [dict(definition_block=b, leaf_nodes=members) for b, members in groups.items() if not surviving[b]]
result = dict(request='post-LSEu4v', source_sha256=sha, local_facts=len(facts),
              fact_kinds=dict(Counter(f['kind'] for f in facts)), facts=facts,
              input_leaves=len(leaves), C_routes=len(cases), closed=closed,
              closed_leaves=sum(len(row['leaf_nodes']) for row in closed),
              open_leaves=len(leaves)-sum(len(row['leaf_nodes']) for row in closed),
              cases=summaries, surviving_C_routes={str(b): rs for b, rs in surviving.items()},
              equality_proved=False, interval_proved=False)
(raw/'local-edge-batches.json').write_text(json.dumps(result, indent=2)+'\n')
print(json.dumps({k: result[k] for k in ['local_facts', 'fact_kinds', 'input_leaves', 'C_routes', 'closed_leaves', 'open_leaves']}))
