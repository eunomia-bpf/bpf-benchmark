"""Capture the existing callback alias analysis without changing lowering."""
import importlib.util
import hashlib
import json
import sys
from pathlib import Path

W = Path('/var/tmp/kprog-worktrees/kprog-copyhelper168')
R = Path('/workspaces/kprog-raw/copyhelper168')
sys.path[:0] = [str(W / 'kprog'), str(W / 'kprog/x86/micro-prog')]
spec = importlib.util.spec_from_file_location('native_probe', W / 'kprog/x86/micro-prog/generate_micro_sim_proofs.py')
m = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = m
spec.loader.exec_module(m)
insns, functions, end, _ = m.parse_native_linked_program('trusted_x86', Path('/workspaces/kprog-raw/copyhelper158/gen/x86_kvm_corpus_20261201_164031_677736-post-fg2gAp'))
states, edges = {}, set()
m.check_definedness([*insns, *(i for body in functions.values() for i in body)], {}, end, m, packet_abi=False, incoming_states=states, cfg_edges=edges)
from verifier_shaping import x86_stack_reload_bounds
disjoint, memory = set(), {}
x86_stack_reload_bounds(insns, states, isa=m, subfunctions=functions.values(), count_disjoint=disjoint, scalar_memory=memory)
by = {i.addr: i for i in insns}
ri = {r: n for n, r in enumerate(dict.fromkeys(v[0] for v in m.REGS.values()))}
captured = []
def trace(frame, event, arg):
    if event == 'return' and frame.f_code.co_name == 'callback_disjoint':
        d = frame.f_locals
        writes = []
        for key, (dest, size, source) in d.get('writes', {}).items():
            pc = key[0] if isinstance(key, tuple) else key
            writes.append(dict(pc=hex(pc), kind='implicit_return' if isinstance(key, tuple) else 'explicit', destinations=sorted(dest), size=size, source=sorted(source)))
        facts = {hex(pc): {reg: sorted(v) if isinstance(v, frozenset) else v for reg, v in st.items()} for pc, st in d.get('facts', {}).items()}
        captured.append(dict(slot=d['slot'], result=arg, stopped_line=frame.f_lineno, roots=sorted(d.get('roots', set())), writes=writes, facts=facts))
    return trace
sys.settrace(trace)
for pc in (0x10b0, 0x10c4):
    slot = memory['location'](by[pc], by[pc].operands[1])
    memory['callback_disjoint'](0x1089, slot)
memory['callback_disjoint'](0x1089, -232)
sys.settrace(None)
main_writes, main_calls = [], []
for i in insns:
    if not 0xb61 <= i.addr <= 0x10c4:
        continue
    if i.mnemonic == 'call':
        contexts = [s for (_, pc), s in states.items() if pc == i.addr]
        main_calls.append(dict(pc=hex(i.addr), symbol=i.reloc_symbol,
            destination=memory['location'](i, 'QWORD PTR [rdi]'),
            arguments=[{r: dict(alias=s.aliases[ri[r]], tag=s.tags[ri[r]], constant=s.constants[ri[r]]) for r in ['X86_RDI', 'X86_RSI', 'X86_RDX']} for s in contexts],
            pair_disjoint={str(slot): (i.addr, slot) in disjoint for slot in [-200, -192]}))
    if i.operands and m.is_mem(i.operands[0]) and i.mnemonic not in {'cmp', 'test', 'lea', 'nop'}:
        loc = memory['location'](i, i.operands[0])
        size = m.operand_width(i.operands[0]) // 8
        main_writes.append(dict(pc=hex(i.addr), instruction=i.raw, offset=loc, size=size,
            pair_disjoint={str(slot): (i.addr, slot) in disjoint for slot in [-200, -192]}))
report = dict(task='copyhelper162', callbacks=captured, main_writes=main_writes, main_calls=main_calls,
    candidate_content={str(p.relative_to(W)): hashlib.sha256(p.read_bytes()).hexdigest() for p in [W/'kprog/verifier_shaping.py', W/'kprog/x86/micro-prog/generate_micro_sim_proofs.py']})
(R / 'alias-probe.json').write_text(json.dumps(report, indent=2, default=repr) + '\n')
print(json.dumps(dict(callbacks=[{k: v for k,v in c.items() if k not in {'facts', 'writes'}} | {'writes': len(c['writes']), 'facts': len(c['facts'])} for c in captured], main_writes=len(main_writes), main_calls=len(main_calls)), sort_keys=True))

summary=memory['callback_effects'](0x1089)
assert summary is not None
assert memory['callback_disjoint'](0x1089,-200) is False
assert memory['callback_disjoint'](0x1089,-192) is False
assert memory['callback_disjoint'](0x1089,-232) is True
print('callback summary:',len(summary['writes']),'writes, two updated fields, unchanged base')
