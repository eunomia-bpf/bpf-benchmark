"""Replay paired private stores under necessary source guard constraints.

No source instruction is changed. External demanded tags and volatile read
identities remain attached to the original frontier nodes. A retained pair is
an open obligation, not a feasible source execution.
"""
import ast
from collections import Counter, deque
from functools import lru_cache
import gzip
import hashlib
import json
from pathlib import Path
import re

raw = Path('/workspaces/kprog-raw/xlsframe58')
source = Path('/var/tmp/kprog-tmp/xlsframe51/ir.json')
J = json.loads(source.read_text())
D = J['defs']
B = {None if k == 'null' else int(k): v for k, v in J['blocks'].items()}
sha = hashlib.sha256(source.read_bytes()).hexdigest()
def op(v):
    return D.get(v, {}).get('operation', '').split(', !')[0]
module = ast.parse(Path('/workspaces/repository/kprog/results/verify-tasks/xlsframe49/frontiers.py').read_text())
functions = [n for n in module.body if isinstance(n, ast.FunctionDef) and n.name in ['bits', 'events']]
exec(compile(ast.fix_missing_locations(ast.Module(body=functions, type_ignores=[])), 'source-projections', 'exec'))
prior = json.loads(Path('/workspaces/kprog-raw/xlsframe49/complete-frontiers.json').read_text())
frontier = json.loads(Path('/workspaces/kprog-raw/xlsframe50/joint-refined.json').read_text())
cases = json.loads(Path('/workspaces/kprog-raw/xlsframe57/scalar-batches.json').read_text())
assert sha == prior['source_sha256'] == frontier['source_sha256'] == cases['source_sha256']
rows = {r['value']: r for r in prior['frontiers'] if r.get('cell') == '%1004'}
leaves = [n for n in frontier['roots'][1]['leaves'] if n['kind'] == 'scalar obligation' and n['payload'] in rows]
assert len(rows) == 41 and len(leaves) == 93
succ = {n: {int(t) for line in ls for t in re.findall(r'label %(\d+)', line)} for n, ls in B.items()}
parents = {n: set() for n in B}
for n, targets in succ.items():
    for target in targets:
        parents[target].add(n)
ps, ts, uses, escapes = events('%1004', '%995', 32)
assert not escapes
def reach(start, edges):
    work, seen = [start], set()
    while work:
        n = work.pop()
        if n not in seen:
            seen.add(n)
            work.extend(edges[n] - seen)
    return seen

def replay(row, incoming, live=None):
    value, block = row['value'], row['block']
    assert row['tag'][:4] == ['load', '%995', 32, 4]
    tag_value = row['tag'][4]
    pi = next(i for i, l in enumerate(B[block]) if l.startswith(value+' ='))
    ti = next(i for i, l in enumerate(B[block]) if l.startswith(tag_value+' ='))
    assert D[tag_value]['block'] == block and ti < pi
    assert not any(ti < i < pi for i, _ in ps.get(block, []))
    if live is not None and block not in live:
        return {}, 0
    start = block, ti, None, None
    todo, previous, found = deque([start]), {start: None}, {}
    while todo:
        state = todo.popleft()
        n, limit, p, t = state
        pe = [(i, v) for i, v in ps.get(n, []) if i < limit]
        te = [(i, v, nibble) for i, v, nibble in ts.get(n, []) if i < limit]
        if p is None and pe:
            p = n, pe[-1][0]
        if t is None and te:
            t = n, te[-1][0]
        if p is not None and t is not None:
            if (p, t) not in found:
                witness, cursor = [], state
                while cursor is not None:
                    witness.append(cursor[0])
                    cursor = previous[cursor]
                found[p, t] = witness
            continue
        assert parents[n], 'entry without both stores'
        for pred in parents[n]:
            if n in incoming and incoming[n] != pred:
                continue
            if live is not None and pred not in live:
                continue
            child = pred, len(B[pred]), p, t
            if child not in previous:
                previous[child] = state
                todo.append(child)
    return found, len(previous)

replayed = []
for row in rows.values():
    pairs, visited = replay(row, {})
    expected = {(tuple(p['payload_store']), tuple(p['tag_store'])) for p in row['pairs']}
    assert set(pairs) == expected
    definitions = []
    for pair in row['pairs']:
        p, t = tuple(pair['payload_store']), tuple(pair['tag_store'])
        assert next(v for i, v in ps[p[0]] if i == p[1]) == pair['payload']
        assert list(next(nib for i, _, nib in ts[t[0]] if i == t[1])) == pair['nibble']
        witness = pairs[p, t]
        assert witness[-1] == row['block'] and all(b in succ[a] for a, b in zip(witness, witness[1:]))
        definitions.append(dict(**pair, store_to_read_witness=witness))
    replayed.append(dict(value=row['value'], block=row['block'], observed_tag=row['tag'],
                         external_frontier_nodes=[dict(node=n['node'], demanded_tag=n['tag'], demand=n['demand']) for n in leaves if n['payload'] == row['value']],
                         visited=visited, pairs=definitions))
    print(json.dumps(dict(replayed_reads=len(replayed), pairs=sum(len(r['pairs']) for r in replayed))), flush=True)

surviving = {v: [] for v in rows}
contexts = []
for case in cases['routes']:
    incoming = {int(b): p for b, p in case['restricted_incoming'].items()}
    edges = {n: {t for t in targets if t not in incoming or incoming[t] == n} for n, targets in succ.items()}
    reverse = {n: set() for n in B}
    for n, targets in edges.items():
        for target in targets:
            reverse[target].add(n)
    live = reach(None, edges) & reach(60811, reverse)
    reads = []
    for value, row in rows.items():
        pairs, visited = replay(row, incoming, live)
        if pairs:
            surviving[value].append(case['route'])
        reads.append(dict(value=value, visited=visited, pairs=[dict(payload_store=p, tag_store=t) for p, t in sorted(pairs)]))
    contexts.append(dict(route=case['route'], C_value=case['value'], guards=case['guards'],
                         incoming=incoming, reads=reads))
    print(json.dumps(dict(C_routes=len(contexts), surviving_pairs=sum(len(r['pairs']) for r in reads))), flush=True)

closed = [n['node'] for n in leaves if not surviving[n['payload']]]
summary = dict(request='post-LSEu4v', source_sha256=sha, input_scalar_obligations=2347,
               frontier_path='/workspaces/kprog-raw/xlsframe50/joint-refined.json',
               frontier_sha256=hashlib.sha256(Path('/workspaces/kprog-raw/xlsframe50/joint-refined.json').read_bytes()).hexdigest(),
               batch_reads=len(rows), batch_leaves=len(leaves), replayed_pairs=sum(len(r['pairs']) for r in replayed),
               C_routes=len(contexts), expanded_leaf_pair_cases=sum(len(rows[n['payload']]['pairs']) for n in leaves),
               constant_pair_cases=sum(p['payload'] == 'null' or p['payload'].startswith('inttoptr (i64') for r in replayed for p in r['pairs']),
               closed_original_obligations=len(closed), remaining_original_obligations=2347-len(closed), closed=closed,
               surviving_C_routes=surviving, equality_proved=False, interval_proved=False,
               limitation='Necessary CFG and incoming-edge constraints; complete A-prefix, scalar conditions and all C memory guards remain attached and open.')
(raw/'paired-summary.json').write_text(json.dumps(summary, indent=2)+'\n')
with gzip.open(raw/'paired-evidence.json.gz', 'wt') as f:
    json.dump(dict(summary=summary, reads=replayed, contexts=contexts), f)
print(json.dumps(summary), flush=True)
