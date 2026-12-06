"""Check native callback commit paths; keep bounded-edge hypotheses explicit."""
import hashlib
import json
import re
from pathlib import Path

RAW = Path('/workspaces/kprog-raw/copyhelper161')
PREV = Path('/workspaces/kprog-raw/copyhelper159')
callback = [i for i in json.loads((PREV/'native-functions.json').read_text()) if i['function']=='native_link_sub_4957']
by = {int(i['pc'], 16): i for i in callback}
pcs = list(by)
following = dict(zip(pcs, pcs[1:]))
def edges(pc):
    i = by[pc]
    if i['op'] == 'ret':
        return []
    if i['op'].startswith('j'):
        target = int(i['args'][0].split()[0], 16)
        return [target] if i['op']=='jmp' else [following[pc], target]
    return [following[pc]] if pc in following else []
graph = {pc: edges(pc) for pc in pcs}
def walk(start, barriers=(), removed=()):
    todo, seen, terminals = [start], set(), set()
    while todo:
        pc=todo.pop()
        if pc in seen or pc in barriers:
            continue
        seen.add(pc)
        succ = [q for q in graph[pc] if (pc,q) not in removed]
        if not succ:
            terminals.add(pc)
        todo.extend(succ)
    return seen, terminals
length_store = 0x4b6e
cursor_stores = {0x4be8, 0x4c31, 0x4c7c}
infeasible = {(0x4b79, 0x4c0d), (0x4b86, 0x4c0d)}
assert by[length_store]['args'] == ['DWORD PTR [rbx+0x38]', 'eax']
assert all(by[p]['op']=='mov' and by[p]['args']==['QWORD PTR [rbx+0x30]', 'r12'] for p in cursor_stores)
assert by[0x4b99]['op']=='lea' and by[0x4b99]['args']==['r12', '[rdi+r8*1]']
reachable, exits = walk(following[length_store], cursor_stores, infeasible)
assert not exits, ('uncommitted exit', sorted(exits))
plain, plain_exits = walk(following[length_store], cursor_stores)
assert plain_exits == {0x4c1b}
# No path from the update to a cursor commit avoids the equal cursor LEA.
before_cursor, before_exits = walk(following[length_store], {0x4b99}, infeasible)
assert not before_exits
assert not (before_cursor & cursor_stores)
# The source displacement used by the LEA survives after its range checks.
bad = []
for pc in reachable:
    if pc >= 0x4b99:
        continue
    i = by[pc]
    if i['args'] and i['args'][0] in {'r8','r8d','rdi','edi'} and i['op'] not in {'cmp','test','sub'}:
        bad.append(i)
assert not bad
report = dict(task='copyhelper161', native_input_sha256=hashlib.sha256((PREV/'native-functions.json').read_bytes()).hexdigest(),
    length_store=hex(length_store), cursor_stores=sorted(map(hex,cursor_stores)), cursor_definition='0x4b99',
    hypotheses=['cursor-base == zext_u32(remaining)', '0 <= remaining <= 4096',
        'non-pair writes preserve cursor, remaining and base',
        'consumed == min(name,remaining)+(name<remaining)'],
    removed_edges=[list(map(hex,e)) for e in sorted(infeasible)],
    proof=dict(uncommitted_returns_without_hypotheses=sorted(map(hex,plain_exits)),
        uncommitted_terminals_with_hypotheses=sorted(map(hex,exits)),
        reachable_after_length_store=len(reachable), cursor_definition_dominates_commits=True),
    scope='Conditional callback control-flow obligation only; no whole-program invariant or rematerialization selected.')
(RAW/'path-proof.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report['proof'],sort_keys=True))

# Run the same pending/committed check in the main function. This identifies
# the exact control-flow obligation; the native arithmetic proof remains a
# separately stated hypothesis rather than deleting an edge in production.
main = json.loads((PREV/'native-instructions.json').read_text())
by = {int(i['pc'],16): i for i in main}
pcs = list(by)
following = dict(zip(pcs,pcs[1:]))
graph = {pc:edges(pc) for pc in pcs}
main_length = 0xf5f
main_cursors = {0xfce,0xfe5,0x1000,0x103f}
main_removed = {(0xf66,0x1095),(0xf73,0x1095)}
for p in main_cursors:
    assert by[p]['args']==['QWORD PTR [rsp+0x60]','r12']
    previous = pcs[pcs.index(p)-1]
    assert by[previous]['op']=='add' and by[previous]['args']==['r12','r15']
pending, terminals = walk(following[main_length],main_cursors,main_removed)
assert 0x10b0 not in pending and not terminals
all_pending, _ = walk(following[main_length],main_cursors)
assert 0x10b0 in all_pending
before_init,_=walk(pcs[0],{0xc35})
assert 0x10b0 not in before_init
valid_edges={pc:[q for q in qs if (pc,q) not in main_removed] for pc,qs in graph.items()}
work, seen, failures=[(following[0xc35],'valid')],set(),[]
while work:
    pc,phase=work.pop()
    if (pc,phase) in seen:
        continue
    seen.add((pc,phase))
    if pc==0x10b0:
        if phase!='valid': failures.append([hex(pc),phase])
        continue
    if pc==main_length:
        if phase!='valid': failures.append([hex(pc),phase])
        phase='pending'
    if pc in main_cursors:
        if phase!='pending': failures.append([hex(pc),phase])
        phase='valid'
    if pc==0x1089 and phase!='valid': failures.append([hex(pc),phase])
    work.extend((q,phase) for q in valid_edges[pc])
assert not failures,failures
report['main_proof']=dict(initialization_length_store_dominates_reload=True,
    length_store=hex(main_length),cursor_stores=sorted(map(hex,main_cursors)),
    removed_edges=[list(map(hex,e)) for e in sorted(main_removed)],
    uncommitted_reload_without_hypotheses=0x10b0 in all_pending,
    uncommitted_reload_with_hypotheses=0x10b0 in pending,
    reachable_phase_states=len(seen),phase_failures=failures,
    hypotheses=['native inline update implements bounded recurrence',
        'non-pair writes preserve cursor, remaining and base',
        'callback summary preserves the bounded relation',
        'both initializer arms establish the bounded relation'])
(RAW/'path-proof.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report['main_proof'],sort_keys=True))
