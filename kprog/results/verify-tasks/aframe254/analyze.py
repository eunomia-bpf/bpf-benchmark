import collections
import hashlib
import importlib.util
import json
import os
import re
from pathlib import Path

R = Path('/workspaces/kprog-raw/aframe254')
W = Path(os.environ.get('KPROG_WORKTREE', '/workspaces/repository'))
P = Path('/workspaces/kprog-raw/aframe251/P-disassembly.txt')
spec = importlib.util.spec_from_file_location('ts', W/'kprog/arm64/trusted_specializer.py')
ts = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ts)
body = ts.gen.parse_flat_instructions(P.read_text())
by = {i.addr: i for i in body}
following = {i.addr: j.addr for i, j in zip(body, body[1:])}
effects, successors = {}, {}
regs = lambda text: {int(x) for x in re.findall(r'\b[xw](\d+)\b', text)}
readonly = set('cmp cmn tst b ret cbz cbnz tbz tbnz str strb strh stur sturb sturh stp nop'.split())
for i in body:
    operands = ', '.join(i.operands)
    written = set()
    if i.mnemonic in ts.gen.GPR_WRITE_OPS:
        written = regs(', '.join(i.operands[:2 if i.mnemonic == 'ldp' else 1]))
    elif i.mnemonic not in readonly and not i.mnemonic.startswith('b.'):
        # An unknown instruction mentioning either register cannot preserve it.
        written = regs(operands)
    if '[' in operands and (']!' in operands or '],' in operands):
        written |= regs(operands[operands.index('['):].split(',')[0])
    effects[i.addr] = written
    edges = [following[i.addr]] if i.addr in following else []
    if i.mnemonic in {'ret', 'br'}:
        edges = []
    if i.mnemonic == 'b' or i.mnemonic.startswith('b.') or i.mnemonic in {'cbz', 'cbnz', 'tbz', 'tbnz'}:
        target = ts.gen.branch_target(i.operands[-1])
        assert target in by
        edges = [target] + ([] if i.mnemonic == 'b' else edges)
    successors[i.addr] = edges

pred = collections.defaultdict(list)
for a, edges in successors.items():
    for b in edges:
        pred[b].append(a)

def transfer(a, incoming):
    i = by[a]
    args = [re.sub(r'#0x10\b', '#16', op) for op in i.operands]
    if i.mnemonic == 'add' and args == ['x10', 'x9', '#16']:
        return {'ADD'}
    if i.mnemonic == 'sub' and args == ['x9', 'x10', '#16']:
        return {'SUB'}
    if i.mnemonic in {'bl', 'blr'} or effects[a] & {9, 10}:
        return {'unknown'}
    return incoming

entry = body[0].addr
before = {a: set() for a in by}
after = {a: set() for a in by}
rounds = 0
while True:
    changed = False
    rounds += 1
    for i in body:
        a = i.addr
        v = {'unknown'} if a == entry else set().union(*(after[p] for p in pred[a]))
        out = transfer(a, v)
        if v != before[a] or out != after[a]:
            before[a], after[a], changed = v, out, True
    if not changed:
        break
assert before[0x3cc4] == {'ADD', 'SUB'}, before[0x3cc4]

def witness(start, end):
    queue = collections.deque([start])
    previous = {start: None}
    while queue:
        a = queue.popleft()
        if a == end:
            result = []
            while a is not None:
                result.append(a)
                a = previous[a]
            return list(reversed(result))
        if a != start and (effects[a] & {9, 10} or by[a].mnemonic in {'bl', 'blr'}):
            continue
        for b in successors[a]:
            if b not in previous:
                previous[b] = a
                queue.append(b)
    raise AssertionError('missing syntactic path')

path = witness(0x15b8, 0x3cc4)
loop = [by[a] for a in range(0x3cc4, 0x3ce4, 4)]
assert not any(regs(', '.join(i.operands)) & {9, 10} for i in loop)
assert all(i.mnemonic not in {'bl', 'blr', 'br', 'ret'} for i in loop)
loop_exits = sorted({b for i in loop for b in successors[i.addr] if b not in {j.addr for j in loop}})
assert loop_exits == [0x3ce4, 0x3e3c]

evidence_addresses = [0x1c, 0x2bc, 0x2c4, 0x1534, 0x155c, 0x1564, 0x1590, 0x15b8, 0x3ac4, 0x3cc4, 0x3e60, 0x3eb4]
report = {
    'request': 'arm64_qemu_corpus_19700101_000002_713901-post-HZ4h1r',
    'native_disassembly_sha256': hashlib.sha256(P.read_bytes()).hexdigest(),
    'loop_entry': '0x3cc4', 'fixed_point_rounds': rounds,
    'establishing_forms_at_entry': sorted(before[0x3cc4]),
    'SUB_to_loop_syntactic_path': [hex(a) for a in path],
    'path_limit': 'CFG witness only; branch predicates and memory feasibility are not proved',
    'loop_registers': sorted(set().union(*(regs(', '.join(i.operands)) for i in loop))),
    'loop_exits': [hex(a) for a in loop_exits],
    'instructions': [{'P': hex(a), 'instruction': by[a].mnemonic + ' ' + ', '.join(by[a].operands)} for a in evidence_addresses],
    'width': 'ADD X10,X9,#16 and SUB X9,X10,#16 are 64-bit; both X10 origins 0x1564 and 0x1590 write 64-bit values',
    'tag_obligation': 'SUB-origin X10 must be proved SCALAR or STACK before reconstructing it with the ordinary ADD operation',
    'conditional_RAW_ABI_trace': 'If stack[40] retains ABI from LDR X8,[X28] at 0x2bc, LDR X9,[SP,#40], ADD X8,X9,#64 and LDR X10,[X8] preserve ABI; SUB X9,X10,#16 produces SCALAR. The missing complete spill/alias/helper proof is not replaced by this conditional trace.',
}
(R/'instruction-evidence.json').write_text(json.dumps(report, indent=2)+'\n')
print('relation origins at loop: ADD,SUB; rounds:', rounds)
print('SUB-to-loop syntactic path instructions:', len(path))
print('X9/X10 are absent in the 8-instruction byte loop; exits:', report['loop_exits'])
