"""Check necessary CFG coexistence facts for every non-stack scalar producer.

Every C graph route is retained. Only singleton, non-self-loop phi blocks can
restrict incoming CFG edges. Other guards are omitted, giving an overapproximation.
A producer excluded from every route closes all leaves with that definition.
"""
from collections import Counter
from pathlib import Path
import hashlib
import json
import re

raw = Path('/workspaces/kprog-raw/xlsframe57')
source = Path('/var/tmp/kprog-tmp/xlsframe51/ir.json')
frontier = Path('/workspaces/kprog-raw/xlsframe50/joint-refined.json')
components = Path('/workspaces/kprog-raw/xlsframe56/cfg-components.json')
s = json.loads(source.read_text())
g = json.loads(frontier.read_text())
cc = json.loads(components.read_text())
sha = hashlib.sha256(source.read_bytes()).hexdigest()
assert sha == g['source_sha256'] == cc['source_sha256']
blocks = {None if k == 'null' else int(k): v for k, v in s['blocks'].items()}
succ = {b: {int(t) for line in lines for t in re.findall(r'label %(\d+)', line)}
        for b, lines in blocks.items()}
nodes = g['nodes']
routes = []

def visit(node, guards, chain):
    assert node not in chain, 'C frontier cycle needs a separate fixed-point proof'
    n = nodes[node]
    if not n['edges']:
        assert n['kind'] in ['constant payload', 'excluded by demanded tag']
        if n['kind'] == 'constant payload':
            assert n['tag'] == ['constant', 4]
            routes.append(dict(leaf=node, value=n['value'], guards=guards))
    for edge in n['edges']:
        visit(edge['child'], guards+[edge['guard']], chain | {node})

visit(g['roots'][2]['root'], [], set())
leaves = [n for n in g['roots'][1]['leaves'] if n['kind'] == 'scalar obligation']
assert len(leaves) == 2347
groups = {}
for n in leaves:
    definition = s['defs'].get(n['payload'])
    assert definition == n['definition']
    block = definition['block'] if definition else None
    groups.setdefault(block, []).append(n['node'])

def reach(start, edges):
    seen = set()
    todo = [start]
    while todo:
        b = todo.pop()
        if b in seen:
            continue
        seen.add(b)
        todo.extend(edges[b]-seen)
    return seen

def singleton(b):
    return cc['sizes'][cc['component']['null' if b is None else str(b)]] == 1 and b not in succ[b]

case_results = []
surviving = {b: [] for b in groups}
for rid, route in enumerate(routes):
    incoming = {60756: 60753, 60762: 60756, 60773: 60762}
    mandatory = {None, 60811}
    conflicts = []
    for guard in route['guards']:
        assert guard['kind'] in ['incoming edge', 'condition', 'last stores on one path', 'last tag store', 'identity']
        if guard['kind'] == 'incoming edge':
            b, p = guard['block'], guard['predecessor']
            assert b in succ[p]
            mandatory.update([b, p])
            if singleton(b):
                if b in incoming and incoming[b] != p:
                    conflicts.append(b)
                incoming[b] = p
        elif guard['kind'] in ['last stores on one path', 'last tag store']:
            # Retaining the read and store blocks is necessary; ignoring the
            # last-store identity and instruction ordering only admits more paths.
            mandatory.add(guard['read_block'])
            if guard['kind'] == 'last stores on one path':
                mandatory.update([guard['payload_store'][0], guard['tag_store'][0]])
            else:
                mandatory.add(guard['store'][0])
    for b, p in incoming.items():
        assert singleton(b)
        mandatory.update([b, p])
    edges = {b: {t for t in ts if t not in incoming or incoming[t] == b} for b, ts in succ.items()}
    reverse = {b: set() for b in edges}
    for b, ts in edges.items():
        for t in ts:
            reverse[t].add(b)
    fwd, back = reach(None, edges), reach(60811, reverse)
    allowed = fwd & back
    facts = []
    if conflicts or not mandatory <= allowed:
        allowed = set()
    else:
        for m in sorted(mandatory, key=str):
            coexist = reach(m, edges) | reach(m, reverse)
            removed = set(groups) & (allowed-coexist)
            if removed:
                facts.append(dict(mandatory_block=m, excluded_definition_blocks=sorted(removed, key=str)))
            allowed &= coexist
    for b in groups:
        if b in allowed:
            surviving[b].append(rid)
    case_results.append(dict(route=rid, **route, restricted_incoming=incoming,
                             mandatory=sorted(mandatory, key=str), conflicts=conflicts,
                             blocks_on_possible_route=len(allowed), facts=facts))

closed = []
opened = []
for b, members in sorted(groups.items(), key=lambda p: str(p[0])):
    row = dict(definition_block=b, leaf_nodes=members, surviving_C_routes=surviving[b])
    (opened if surviving[b] else closed).append(row)
result = dict(request='post-LSEu4v', source_sha256=sha,
              frontier_sha256=hashlib.sha256(frontier.read_bytes()).hexdigest(),
              components_sha256=hashlib.sha256(components.read_bytes()).hexdigest(),
              input_leaves=len(leaves), unique_producers=len({n['payload'] for n in leaves}),
              C_routes=len(routes), C_value_routes=dict(Counter(r['value'] for r in routes)),
              closed_leaves=sum(len(r['leaf_nodes']) for r in closed),
              open_leaves=sum(len(r['leaf_nodes']) for r in opened),
              closed=closed, open=opened, routes=case_results,
              equality_proved=False, interval_proved=False)
(raw/'scalar-batches.json').write_text(json.dumps(result, indent=2)+'\n')
print(json.dumps({k: result[k] for k in ['input_leaves', 'unique_producers', 'C_routes', 'C_value_routes', 'closed_leaves', 'open_leaves']}))
