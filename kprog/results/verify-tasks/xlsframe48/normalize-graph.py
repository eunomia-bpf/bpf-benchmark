"""Keep tag-conditioned scalar provenance explicit before rewriting an offset."""
from pathlib import Path
from collections import Counter, deque
from functools import lru_cache
import json, re, hashlib, gzip

RAW = Path('/workspaces/kprog-raw/xlsframe47')
SOURCE = Path('/var/tmp/kprog-tmp/xlsframe46/ir.json')
J = json.loads(SOURCE.read_text())
D = J['defs']
B = {int(k) if k != 'null' else None: v for k, v in J['blocks'].items()}
old = json.loads(Path('/workspaces/kprog-raw/xlsframe46/cell-offset.json').read_text())
layout = {k: tuple(v) for k, v in old['layout'].items()}
prior = json.load(gzip.open('/workspaces/repository/kprog/results/verify-tasks/xlsframe44/offset-proof.json.gz'))
frontiers = {f['load']: f for f in prior['volatile_payload_frontiers']}

def op(v):
    return D.get(v, {}).get('operation', '').split(', !')[0]

@lru_cache(None)
def bits(v, lo=0, width=4):
    mask = (1 << width) - 1
    if re.fullmatch(r'-?\d+', v):
        return ('constant', (int(v) >> lo) & mask)
    s = op(v)
    m = re.fullmatch(r'(and|or|xor)(?: disjoint)? i\d+ (.*), (.*)', s)
    if m:
        a, b = bits(m[2], lo, width), bits(m[3], lo, width)
        if a[0] == 'constant' and b[0] == 'constant':
            return ('constant', {'and': a[1] & b[1], 'or': a[1] | b[1], 'xor': a[1] ^ b[1]}[m[1]])
        if a[0] == 'constant':
            a, b = b, a
        if b[0] == 'constant':
            if (m[1] == 'and' and b[1] == mask) or (m[1] in ('or', 'xor') and b[1] == 0):
                return a
            if m[1] == 'and' and b[1] == 0:
                return ('constant', 0)
            if m[1] == 'or' and b[1] == mask:
                return ('constant', mask)
        return (m[1], a, b)
    m = re.fullmatch(r'(lshr|shl)(?: nuw| nsw| exact)* i\d+ (%[\w.]+), (\d+)', s)
    if m:
        origin = lo + (int(m[3]) if m[1] == 'lshr' else -int(m[3]))
        if origin >= 0:
            return bits(m[2], origin, width)
        if origin + width <= 0:
            return ('constant', 0)
    m = re.fullmatch(r'(trunc|zext|sext)(?: nneg)? i(\d+) (%[\w.]+) to i\d+', s)
    if m:
        if lo + width <= int(m[2]):
            return bits(m[3], lo, width)
        if m[1] == 'zext' and lo >= int(m[2]):
            return ('constant', 0)
    m = re.fullmatch(r'freeze i\d+ (%[\w.]+)', s)
    if m:
        return bits(m[1], lo, width)
    m = re.fullmatch(r'select i1 (%[\w.]+), i\d+ (.*), i\d+ (.*)', s)
    if m:
        a, b = bits(m[2], lo, width), bits(m[3], lo, width)
        if a == b:
            return a
    m = re.fullmatch(r'load volatile i\d+, ptr (%[\w.]+), align \d+', s)
    if m:
        return ('load', m[1], lo, width, v)
    return ('value', v, lo, width)

def phi(v):
    return {int(p): x for x, p in re.findall(r'\[ (.*?), %(\d+) \]', op(v))} if op(v).startswith('phi ') else None

def unf(v):
    while op(v).startswith('freeze '):
        v = op(v).split()[2]
    return v

tag_evidence = json.loads((RAW / 'cell1020.json').read_text())
assert tag_evidence['source_sha256'] == hashlib.sha256(SOURCE.read_bytes()).hexdigest()
known_tag_sets = {}
for evidence in tag_evidence['frontiers']:
    assert not evidence['tag_entries_without_store']
    assert all(x['nibble'][0] == 'constant' for x in evidence['tag_frontier'])
    known_tag_sets[evidence['block']] = {x['nibble'][1] for x in evidence['tag_frontier']}
select_eliminations = set()

def canonical(tag, payload):
    if tag[0] == 'value':
        tag = bits(unf(tag[1]), tag[2], tag[3])
    payload = unf(payload)
    select = re.fullmatch(r'select i1 (%[\w.]+), ptr (.*), ptr (.*)', op(payload))
    if select:
        condition = re.fullmatch(r'icmp (ne|eq) i8 (%[\w.]+), 0', op(select[1]))
        # Required nibble 4 makes this i8 nonzero, selecting its payload arm.
        if condition and tag == bits(condition[2], 0, 4):
            chosen = unf(select[2] if condition[1] == 'ne' else select[3])
            select_eliminations.add((payload, condition[2], condition[1], chosen))
            payload = chosen
    return tag, payload

# An update preserving this nibble is not the matching tag definition.
rows = []
for row in old['rows']:
    row = dict(row)
    cell = row['cell']
    packed, shift = layout[cell]
    ls = B[row['block']]
    updates = []
    for i in range(row['payload_index'] + 1, len(ls)):
        if re.match(r'store volatile ptr .*?, ptr ' + re.escape(cell) + ',', ls[i]):
            break
        m = re.fullmatch(r'store volatile i64 (.*), ptr ' + re.escape(packed) + r', align 8(?:,.*)?', ls[i])
        if m:
            expression = bits(m[1], shift, 4)
            if expression[:4] == ('load', packed, shift, 4):
                continue
            updates.append(dict(index=i, value=m[1], nibble=expression))
            break
    row['matched_update'] = updates[0] if updates else None
    rows.append(row)

# For stack-tagged values, walk matching control-flow arms. A terminal is
# retained whenever this analysis does not establish a scalar expression.
queue = deque([(('value', '%60500', 0, 4), '%60501'),
               (('value', '%43959', 0, 4), '%.fr122623')])
seen = set()
nodes = []
terminals = []
while queue:
    tag, payload = queue.popleft()
    tag, payload = canonical(tag, payload)
    key = (tag, payload)
    if key in seen:
        continue
    seen.add(key)
    row = dict(tag=tag, payload=payload, payload_definition=D.get(payload))
    children = []
    tp = phi(tag[1]) if tag[0] == 'value' else None
    pp = phi(payload)
    ts = op(tag[1]) if tag[0] == 'value' else ''
    select = re.fullmatch(r'select i1 (%[\w.]+), i8 (.*), i8 (.*)', ts)
    excluded_cell_tag = (tag[:4] == ('load', '%997', 0, 4) and D[tag[4]]['block'] in known_tag_sets and 4 not in known_tag_sets[D[tag[4]]['block']])
    if (tag[0] == 'constant' and tag[1] != 4) or excluded_cell_tag:
        row['status'] = 'excluded tag'
    elif select:
        row['status'] = 'tag select arms'
        children = [(bits(v), payload) for v in select.groups()[1:]]
        row['condition'] = select[1]
    elif tp and pp and tp.keys() == pp.keys():
        row['status'] = 'paired phi'
        children = [(bits(tp[p]), pp[p]) for p in tp]
    elif tp and not pp:
        row['status'] = 'tag phi invariant payload'
        children = [(bits(v), payload) for v in tp.values()]
    elif payload == 'null' or re.fullmatch(r'inttoptr \(i64 -?\d+ to ptr\)', payload):
        value = 0 if payload == 'null' else int(re.search(r'i64 (-?\d+)', payload)[1])
        row.update(status='full-width constant', expression=value, interval=[value, value])
    else:
        m = re.fullmatch(r'load volatile ptr, ptr (%[\w.]+), align \d+', op(payload))
        if m and m[1] in layout and payload in frontiers:
            cell = m[1]
            row.update(status='private cell producers', cell=cell)
            frontier = frontiers[payload]
            assert frontier['address'] == cell
            assert not frontier['entries_without_store']
            reaching = {(s['block'], s['instruction']) for s in frontier['stores']}
            for store in rows:
                if store['cell'] != cell:
                    continue
                if (store['block'], B[store['block']][store['payload_index']]) not in reaching:
                    continue
                if store['payload'] == 'null':
                    children.append((('constant', 4), 'null'))
                elif store['matched_update']:
                    children.append((tuple(store['matched_update']['nibble']), store['payload']))
                else:
                    raise RuntimeError('nonconstant payload has no paired tag update')
        else:
            row['status'] = 'unresolved scalar equality'
            terminals.append(row)
    children = [canonical(t, p) for t, p in children]
    row['children'] = children
    nodes.append(row)
    queue.extend(children)

index = {(tuple(r['tag']), r['payload']): r for r in nodes}
load_summaries = []
for row in nodes:
    if row['status'] != 'private cell producers':
        continue
    todo = [row]
    visited = set()
    open_nodes = []
    constants = set()
    while todo:
        node = todo.pop()
        key = (tuple(node['tag']), node['payload'])
        if key in visited:
            continue
        visited.add(key)
        if node['status'] == 'unresolved scalar equality':
            open_nodes.append(dict(tag=node['tag'], payload=node['payload']))
        if node['status'] == 'full-width constant':
            constants.add(node['expression'])
        for tag, payload in node['children']:
            todo.append(index[(tuple(tag), payload)])
    load_summaries.append(dict(load=row['payload'], cell=row['cell'],
                               block=D[row['payload']]['block'], nodes=len(visited),
                               open_nodes=open_nodes, constants=sorted(constants),
                               conditional_interval=[min(constants), max(constants)] if not open_nodes and constants else None))

pairing = {}
for cell, (packed, shift) in layout.items():
    counts = Counter()
    unpaired = []
    repeated = []
    escapes = []
    relevant = {(r['block'], r['payload_index']): r for r in rows if r['cell'] == cell}
    for block, lines in B.items():
        last = None
        for position, line in enumerate(lines):
            if re.search(re.escape(cell) + r'(?![\w.])', line):
                if not (re.match(r'(?:%[\w.]+ = )?(?:load|store) ', line)
                        or line.startswith(cell + ' = alloca ')
                        or re.fullmatch(r'call void @llvm\.lifetime\.(?:start|end)\.p0\(i64 8, ptr nonnull '
                                        + re.escape(cell) + r'\)(?:,.*)?', line)):
                    escapes.append(dict(block=block, index=position, instruction=line))
            if re.fullmatch(r'store volatile ptr .*?, ptr ' + re.escape(cell) + r', align 8(?:,.*)?', line):
                last = position
            m = re.fullmatch(r'store volatile i64 (.*), ptr ' + re.escape(packed) + r', align 8(?:,.*)?', line)
            if not m:
                continue
            tag = bits(m[1], shift, 4)
            if tag[:4] == ('load', packed, shift, 4):
                kind = 'preserved nibble'
            elif tag[0] == 'constant' and tag[1] != 4:
                kind = 'excludes stack tag'
            elif last is not None:
                kind = 'paired payload'
                store = relevant.get((block, last))
                if store and store['matched_update'] and tag != tuple(store['matched_update']['nibble']):
                    repeated.append(dict(block=block, index=position, tag=tag))
            else:
                kind = 'unpaired tag definition'
                unpaired.append(dict(block=block, index=position, tag=tag))
            counts[kind] += 1
    pairing[cell] = dict(counts=dict(counts), unpaired=unpaired,
                         later_different_tag_updates=repeated, escaping_uses=escapes)

report = dict(select_eliminations=sorted(select_eliminations), request='post-LSEu4v', source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
              retained_instruction=139065, retained_processed=9434,
              rows=rows, nodes=nodes, terminals=terminals, load_summaries=load_summaries,
              global_pairing=pairing,
              summary=dict(Counter(r['status'] for r in nodes)),
              equality_proved=not terminals, interval_proved=False)
(RAW / 'normalized-graph.json').write_text(json.dumps(report, indent=2) + '\n')
print('Tag-conditioned graph:', report['summary'])
print('Nonconstant stores:', sum(r['payload'] != 'null' for r in rows),
      'with matched tag:', sum(r['payload'] != 'null' and r['matched_update'] is not None for r in rows))
print('Constants:', sorted({r['expression'] for r in nodes if r['status'] == 'full-width constant'}))
print('Open terminals:', len(terminals))
print('Global pairing exceptions:', {c: (len(p['unpaired']), len(p['later_different_tag_updates']), len(p['escaping_uses'])) for c, p in pairing.items()})
for r in load_summaries:
    print(r['cell'], r['block'], 'open', len(r['open_nodes']), 'interval', r['conditional_interval'])
