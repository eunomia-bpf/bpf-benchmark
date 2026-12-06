"""Prune incompatible singleton source guards over the entire A graph.

The C routes are exhaustive paths of its guarded frontier. A scalar closes only
when every C route excludes every A graph path to that scalar. Graph reachability
overapproximates correlated guards and retains all cyclic graph paths.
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
prior = json.loads((raw/'scalar-batches.json').read_text())
sha = hashlib.sha256(source.read_bytes()).hexdigest()
assert sha == g['source_sha256'] == cc['source_sha256'] == prior['source_sha256']
nodes = g['nodes']
succ = {None if b == 'null' else int(b):
        {int(t) for line in lines for t in re.findall(r'label %(\d+)', line)}
        for b, lines in s['blocks'].items()}

def singleton(b):
    return cc['sizes'][cc['component']['null' if b is None else str(b)]] == 1 and b not in succ[b]

leaves = [n for n in g['roots'][1]['leaves'] if n['kind'] == 'scalar obligation']
surviving = {n['node']: [] for n in leaves}
cases = []
for route in prior['routes']:
    incoming = {int(b): p for b, p in route['restricted_incoming'].items()}
    conditions = {}
    stores = {}
    conflicts = []
    for guard in route['guards']:
        if guard['kind'] == 'condition':
            v = guard['value']
            if singleton(s['defs'][v]['block']):
                if v in conditions and conditions[v] != guard['truth']:
                    conflicts.append(v)
                conditions[v] = guard['truth']
        if guard['kind'] == 'last stores on one path' and singleton(guard['read_block']):
            key = guard['read_block'], guard['cell']
            value = guard['payload_store'], guard['tag_store']
            if key in stores and stores[key] != value:
                conflicts.append(str(key))
            stores[key] = value

    def reason(guard):
        if guard['kind'] == 'incoming edge':
            b = guard['block']
            if b in incoming and incoming[b] != guard['predecessor']:
                assert singleton(b)
                return 'opposite singleton phi predecessor'
        if guard['kind'] == 'condition':
            v = guard['value']
            if v in conditions and conditions[v] != guard['truth']:
                return 'opposite singleton condition'
        if guard['kind'] == 'last stores on one path':
            key = guard['read_block'], guard['cell']
            if key in stores and stores[key] != (guard['payload_store'], guard['tag_store']):
                return 'different last stores at one singleton read'
        return None

    work = [] if conflicts else [g['roots'][1]['root']]
    seen = set()
    rejected = []
    while work:
        i = work.pop()
        if i in seen:
            continue
        seen.add(i)
        for ei, edge in enumerate(nodes[i]['edges']):
            why = reason(edge['guard'])
            if why:
                rejected.append(dict(node=i, edge=ei, child=edge['child'], reason=why, guard=edge['guard']))
            else:
                work.append(edge['child'])
    retained = [n['node'] for n in leaves if n['node'] in seen]
    for i in retained:
        surviving[i].append(route['route'])
    cases.append(dict(route=route['route'], C_value=route['value'], conflicts=conflicts,
                      reached=len(seen), retained_scalar_leaves=len(retained), rejected=rejected))
closed = [n['node'] for n in leaves if not surviving[n['node']]]
result = dict(request='post-LSEu4v', source_sha256=sha,
              frontier_sha256=hashlib.sha256(frontier.read_bytes()).hexdigest(),
              input_leaves=len(leaves), C_routes=len(cases), closed_leaves=len(closed),
              open_leaves=len(leaves)-len(closed), closed=closed,
              surviving_C_routes={str(k): v for k, v in surviving.items()}, cases=cases,
              proof_rules=dict(Counter(r['reason'] for c in cases for r in c['rejected'])),
              equality_proved=False, interval_proved=False)
(raw/'guard-batches.json').write_text(json.dumps(result, indent=2)+'\n')
print(json.dumps({k: result[k] for k in ['input_leaves', 'C_routes', 'closed_leaves', 'open_leaves', 'proof_rules']}))
