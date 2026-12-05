"""Retained-source provenance of the remaining private stack-payload cell."""
from collections import Counter, deque
from functools import lru_cache
from pathlib import Path
import ast
import hashlib
import json
import re

raw = Path('/workspaces/kprog-raw/xlsframe47')
source = Path('/var/tmp/kprog-tmp/xlsframe46/ir.json')
j = json.loads(source.read_text())
D = j['defs']
B = {int(k) if k != 'null' else None: v for k, v in j['blocks'].items()}
# Use the predecessor's bit projection, preserving its exact interpretation.
helpers = ast.parse(Path('/var/tmp/kprog-tmp/xlsframe48/experiment/offset-graph.py').read_text())
functions = [n for n in helpers.body if isinstance(n, ast.FunctionDef) and n.name in ('op', 'bits')]
exec(compile(ast.Module(body=functions, type_ignores=[]), '<retained-bit-projection>', 'exec'))
parents = {n: set() for n in B}
stores = {}
uses = Counter()
escapes = []
for block, lines in B.items():
    for position, line in enumerate(lines):
        if line.startswith(('br ', 'switch ', 'i64 ', 'i32 ', 'i16 ', 'i8 ')):
            for target in re.findall(r'label %(\d+)', line):
                parents[int(target)].add(block)
        if not re.search(r'%1020(?![\w.])', line):
            continue
        store = re.fullmatch(r'store volatile ptr (.*), ptr %1020, align 8(?:,.*)?', line)
        if store:
            uses['store'] += 1
            updates = []
            for index in range(position + 1, len(lines)):
                if re.match(r'store volatile ptr .*?, ptr %1020,', lines[index]):
                    break
                m = re.fullmatch(r'store volatile i64 (.*), ptr %997, align 8(?:,.*)?', lines[index])
                if not m:
                    continue
                nibble = bits(m[1], 0, 4)
                if nibble[:4] == ('load', '%997', 0, 4):
                    continue
                updates.append(dict(index=index, nibble=nibble, value=m[1]))
                break
            stores.setdefault(block, []).append(dict(block=block, index=position,
                payload=store[1], payload_definition=D.get(store[1]),
                paired_update=updates[0] if updates else None))
        elif re.fullmatch(r'%[\w.]+ = load volatile ptr, ptr %1020, align 8(?:,.*)?', line):
            uses['load'] += 1
        elif line.startswith(('%1020 = alloca ', 'call void @llvm.lifetime.')):
            uses['lifetime_or_alloca'] += 1
        else:
            escapes.append(dict(block=block, index=position, instruction=line))

tag_writes = {}
for block, lines in B.items():
    for position, line in enumerate(lines):
        m = re.fullmatch(r'store(?: volatile)? i64 (.*), ptr %997, align 8(?:,.*)?', line)
        if m:
            nibble = bits(m[1], 0, 4)
            if nibble[:4] != ('load', '%997', 0, 4):
                tag_writes.setdefault(block, []).append(dict(block=block, index=position,
                    value=m[1], nibble=nibble))
frontiers = []
for value in ['%.0..0..0..0.608', '%.0..0..0..0.609']:
    block = D[value]['block']
    position = next(i for i, l in enumerate(B[block]) if l.startswith(value + ' ='))
    todo = deque([(block, position)])
    seen = set()
    reaching = {}
    entries = []
    while todo:
        node, limit = todo.popleft()
        if (node, limit) in seen:
            continue
        seen.add((node, limit))
        candidates = [s for s in stores.get(node, []) if s['index'] < limit]
        if candidates:
            s = candidates[-1]
            reaching[(s['block'], s['index'])] = s
        else:
            if not parents[node]:
                entries.append(node)
            todo.extend((p, len(B[p])) for p in parents[node])
    rows = list(reaching.values())
    tag_todo = deque([(block, position)])
    tag_seen = set()
    tag_reaching = {}
    tag_entries = []
    while tag_todo:
        node, limit = tag_todo.popleft()
        if (node, limit) in tag_seen:
            continue
        tag_seen.add((node, limit))
        candidates = [s for s in tag_writes.get(node, []) if s['index'] < limit]
        if candidates:
            s = candidates[-1]
            tag_reaching[(s['block'], s['index'])] = s
        else:
            if not parents[node]:
                tag_entries.append(node)
            tag_todo.extend((p, len(B[p])) for p in parents[node])
    frontiers.append(dict(value=value, block=block, backward_nodes=len(seen),
        entries_without_store=entries, stores=rows,
        tag_frontier=list(tag_reaching.values()), tag_entries_without_store=tag_entries,
        summary=dict(Counter('unpaired' if not s['paired_update'] else
            'tag4' if s['paired_update']['nibble'] == ('constant', 4) else
            'other_tag' if s['paired_update']['nibble'][0] == 'constant' else
            'symbolic_tag' for s in rows))))

report = dict(request='post-LSEu4v', source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
    cell='%1020', packed='%997', shift=0, uses=dict(uses), escapes=escapes,
    total_stores=sum(len(v) for v in stores.values()), frontiers=frontiers,
    equality_proved=False, interval_proved=False)
(raw / 'cell1020.json').write_text(json.dumps(report, indent=2) + '\n')
print('Cell %1020:', report['total_stores'], 'stores;', uses['load'], 'loads;', len(escapes), 'escapes')
for f in frontiers:
    print('block', f['block'], 'backward nodes', f['backward_nodes'],
          'reaching stores', len(f['stores']), 'entry gaps', len(f['entries_without_store']), f['summary'])
