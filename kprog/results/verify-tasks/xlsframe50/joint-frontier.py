"""Retain source guards while expanding both tag/payload operand frontiers.

This constructs a relational proof obligation, not a replacement expression.
Unresolved scalar producers remain named source values.
"""
import argparse
import ast
from collections import Counter, deque
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import re

ap = argparse.ArgumentParser()
ap.add_argument('--source', type=Path, required=True)
ap.add_argument('--prior', type=Path, required=True)
ap.add_argument('--bits-source', type=Path, required=True)
ap.add_argument('--output', type=Path, required=True)
args = ap.parse_args()
J = json.loads(args.source.read_text())
D = J['defs']
B = {int(k) if k != 'null' else None: v for k, v in J['blocks'].items()}

def op(v):
    return D.get(v, {}).get('operation', '').split(', !')[0]

# Reuse the recorded bit-projection definitions verbatim. No source rewriting.
module = ast.parse(args.bits_source.read_text())
definitions = [n for n in module.body if isinstance(n, ast.FunctionDef) and n.name == 'bits']
exec(compile(ast.fix_missing_locations(ast.Module(body=definitions, type_ignores=[])), 'prior-bits', 'exec'))

def frozen(v):
    return tuple(map(frozen, v)) if isinstance(v, (list, tuple)) else v

def phi(v):
    return {int(p): x for x, p in re.findall(r'\[ (.*?), %(\d+) \]', op(v))} if op(v).startswith('phi ') else None

def unf(v):
    while op(v).startswith('freeze '):
        v = op(v).split()[2]
    return v

def canonical(t, p, demand):
    if t[0] == 'value':
        t = bits(unf(t[1]), t[2], t[3])
    return frozen(t), unf(p), frozen(demand)

F = {r['value']: r for r in json.loads((args.prior / 'complete-frontiers.json').read_text())['frontiers']}
T = {frozen(r['tag']): r for r in json.loads((args.prior / 'tag-frontiers.json').read_text())['tags']}
roots = [canonical(('value', '%43959', 0, 4), '%.fr122623', d) for d in [('eq', 4), ('ne', 4)]]
roots += [canonical(('value', '%60500', 0, 4), '%60501', ('eq', n)) for n in [4, 0]]
todo = deque(roots)
index = {}
nodes = []
while todo:
    tag, payload, demand = canonical(*todo.popleft())
    key = tag, payload, demand
    if key in index:
        continue
    index[key] = len(nodes)
    n = dict(tag=tag, payload=payload, demand=demand, definition=D.get(payload), edges=[])
    nodes.append(n)
    tp = phi(tag[1]) if tag[0] == 'value' else None
    pp = phi(payload)
    ts = op(tag[1]) if tag[0] == 'value' else ''
    ps = op(payload)
    select_t = re.fullmatch(r'select i1 (%[\w.]+), i8 (.*), i8 (.*)', ts)
    select_p = re.fullmatch(r'select i1 (%[\w.]+), ptr (.*), ptr (.*)', ps)

    def edge(t, p, guard):
        child = canonical(t, p, demand)
        n['edges'].append(dict(child=child, guard=guard))
        todo.append(child)

    cast = re.fullmatch(r'(?:inttoptr i64|ptrtoint ptr) (.*) to (?:ptr|i64)', ps)
    constant = re.fullmatch(r'inttoptr \(i64 (-?\d+) to ptr\)', payload)
    addition = re.fullmatch(r'add(?: nuw| nsw)* i64 (.*), (-?\d+)', ps)
    if tag[0] == 'constant' and ((demand[0] == 'eq') != (tag[1] == demand[1])):
        n['kind'] = 'excluded by demanded tag'
    elif tp and pp and tp.keys() == pp.keys() and D[tag[1]]['block'] == D[payload]['block']:
        n['kind'] = 'paired phi'
        for pred in tp:
            edge(bits(tp[pred]), pp[pred], dict(kind='incoming edge', block=D[payload]['block'], predecessor=pred))
    elif select_t and select_p and select_t[1] == select_p[1]:
        n['kind'] = 'paired select'
        for arm in [True, False]:
            i = 2 if arm else 3
            edge(bits(select_t[i]), select_p[i], dict(kind='condition', value=select_t[1], truth=arm))
    elif select_t:
        n['kind'] = 'tag select'
        for arm in [True, False]:
            edge(bits(select_t[2 if arm else 3]), payload, dict(kind='condition', value=select_t[1], truth=arm))
    elif select_p:
        n['kind'] = 'payload select'
        arms = [True, False]
        test = re.fullmatch(r'icmp (ne|eq) i8 (%[\w.]+), 0', op(select_p[1]))
        if test and demand == ('eq', 4) and tag == frozen(bits(test[2])):
            arms = [test[1] == 'ne']
            n['kind'] = 'payload select constrained by demanded tag'
        for arm in arms:
            edge(tag, select_p[2 if arm else 3], dict(kind='condition', value=select_p[1], truth=arm))
    elif tp:
        n['kind'] = 'tag phi'
        for pred, value in tp.items():
            edge(bits(value), payload, dict(kind='incoming edge', block=D[tag[1]]['block'], predecessor=pred))
    elif pp:
        n['kind'] = 'payload phi'
        for pred, value in pp.items():
            edge(tag, value, dict(kind='incoming edge', block=D[payload]['block'], predecessor=pred))
    elif cast:
        n['kind'] = 'full-width cast'
        edge(tag, cast[1], dict(kind='identity'))
    elif addition:
        n.update(kind='full-width addition', addend=int(addition[2]))
        edge(tag, addition[1], dict(kind='identity'))
    elif payload in F and tag == frozen(F[payload]['tag']):
        f = F[payload]
        assert not f['entries_without_pair'] and not f['escapes']
        n.update(kind='paired private read', cell=f['cell'], read_block=f['block'])
        for pair in f['pairs']:
            edge(pair['nibble'], pair['payload'], dict(kind='last stores on one path', read_block=f['block'], payload_store=pair['payload_store'], tag_store=pair['tag_store'], cell=f['cell'], packed=tag[1], shift=tag[2]))
    elif tag[0] == 'load' and tag in T:
        f = T[tag]
        assert not f['entries_without_store']
        n['kind'] = 'tag private read'
        for row in f['stores']:
            edge(row['nibble'], payload, dict(kind='last tag store', read_block=D[tag[4]]['block'], packed=tag[1], shift=tag[2], store=[row['block'], row['index']]))
    elif payload == 'null' or re.fullmatch(r'-?\d+', payload) or constant:
        value = 0 if payload == 'null' else int(constant[1]) if constant else int(payload)
        n.update(kind='constant payload', value=value)
    else:
        n['kind'] = 'scalar obligation'
        # These are full-width integer bounds, not stack-relative bounds.
        zext = re.fullmatch(r'zext i(\d+) .* to i64', ps)
        if zext:
            n['interval'] = [0, (1 << int(zext[1])) - 1]
        if payload == '%1270':
            n['interval'] = [-(1 << 63), (1 << 63) - 1]
    if len(nodes) > 200000:
        raise RuntimeError('frontier exceeds bounded analysis size')

for n in nodes:
    for e in n['edges']:
        e['child'] = index[frozen(e['child'])]

def closure(root):
    seen = set()
    work = [index[root]]
    while work:
        n = work.pop()
        if n in seen:
            continue
        seen.add(n)
        work.extend(e['child'] for e in nodes[n]['edges'])
    leaves = [dict(node=i, **nodes[i]) for i in sorted(seen) if not nodes[i]['edges']]
    return dict(root=index[root], nodes=len(seen), leaves=leaves, kinds=dict(Counter(nodes[i]['kind'] for i in seen)))

result = dict(request='post-LSEu4v', source_sha256=hashlib.sha256(args.source.read_bytes()).hexdigest(),
              roots=[closure(r) for r in roots], nodes=nodes,
              joint_frontier=[
                  dict(predecessor=60762, conditions=[['%60500', 'eq', 4], ['%43959', 'ne', 4]], sum=['A', 'C']),
                  dict(predecessor=60762, conditions=[['%60500', 'eq', 4], ['%43959', 'eq', 4]], sum=['A', 'C', '%1270']),
                  dict(predecessor=60769, conditions=[['%60500', 'eq', 0], ['%43959', 'eq', 4]], sum=['A', 'C'])],
              equality_proved=False, interval_proved=False,
              status='guarded source obligations; joint guard feasibility remains open')
args.output.write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps(dict(nodes=len(nodes), edges=sum(len(n['edges']) for n in nodes), roots=[dict(nodes=r['nodes'], leaves=len(r['leaves']), kinds=r['kinds']) for r in result['roots']]), sort_keys=True))
