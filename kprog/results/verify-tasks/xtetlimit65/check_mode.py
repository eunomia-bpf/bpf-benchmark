"""Track the selector mode through native register moves and its direct spill."""
from pathlib import Path
import collections
import json
import sys
import os

WORK = Path(os.environ.get('KPROG_PROOF_ROOT','/workspaces/repository'))
sys.path[:0] = [str(WORK/'kprog/x86/micro-prog'), str(WORK/'kprog')]
import generate_micro_sim_proofs as isa
from helper_abi import helper_prototypes

PROOF = Path('/workspaces/kprog-raw/xtetlimit59/gen/x86_kvm_corpus_20261201_164031_677736-post-13aOPX')
insns, end, _ = isa.parse_native_link_blob('trusted_x86', PROOF)
by_addr = {i.addr: i for i in insns}
following = {a.addr: b.addr for a,b in zip(insns,insns[1:])}

def reg(op):
    value = isa.reg_info(op)
    if value and value[1:] in ((32,0),(64,0)):
        return value[0]
    return None

def direct_slot(op):
    if not isa.is_mem(op):
        return False
    base, index, _, off = isa.parse_mem_terms(op)
    return base == 'X86_RSP' and index == 'X86_REG_NONE' and off == 4

todo = collections.deque([(0x165b,frozenset(['X86_RDI']),False)])
seen = set()
end_states = []
excluded_exits = set()
spills, reloads = set(), set()
while todo:
    pc, facts, slot = todo.popleft()
    if (pc,facts,slot) in seen:
        continue
    seen.add((pc,facts,slot))
    if pc == 0x2147:
        assert 'X86_RDI' in facts
        end_states.append(dict(type_in_edi=True,spill_equals_type=slot))
        continue
    if not 0x165b <= pc < 0x2147:
        excluded_exits.add(hex(pc))
        continue
    i = by_addr[pc]
    before = facts
    facts = set(facts)
    assert i.effects is not None
    facts.difference_update(r for r,mask in i.effects.writes if mask)
    if i.mnemonic == 'call':
        assert i.reloc_symbol in helper_prototypes()
        facts.difference_update(('X86_RAX','X86_RCX','X86_RDX','X86_RSI',
                                'X86_RDI','X86_R8','X86_R9','X86_R10','X86_R11'))
    if i.mnemonic == 'mov' and len(i.operands) == 2:
        dst, src = i.operands
        dr, sr = reg(dst), reg(src)
        if dr and sr in before:
            facts.add(dr)
        if direct_slot(dst):
            assert isa.operand_width(dst) == 32
            slot = sr in before
            spills.add(hex(pc))
        if dr and direct_slot(src):
            assert isa.operand_width(src) == 32
            if slot:
                facts.add(dr)
            reloads.add(hex(pc))
    if i.mnemonic == 'ret':
        excluded_exits.add(hex(pc))
        continue
    if i.mnemonic.startswith('j'):
        assert isa.has_direct_branch_target(i.operands[0])
        target = i.reloc_target if i.reloc_target is not None else isa.branch_target(i.operands[0])
        children = [target] if i.mnemonic == 'jmp' else [following[pc],target]
    else:
        children = [following.get(pc,end)]
    todo.extend((child,frozenset(facts),slot) for child in children)

assert end_states
report = dict(entry='P0x165b',final_comparison='P0x2147',
    relation='EDI at the final comparison equals EDI at the initialization comparison.',
    state_count=len(seen),final_states=len(end_states),direct_spills=sorted(spills),
    direct_reloads=sorted(reloads),excluded_exits=sorted(excluded_exits),
    scope='Register-move and exact direct-slot provenance; helper caller-saved clobbers. This does not certify arbitrary stack aliases or indirect memory writes.',
    alias_obligation='Keep native stores and helper keys. A production matcher must bind the result lifetime and establish that no aliased write changes the saved mode slot.')
Path('/workspaces/kprog-raw/xtetlimit65/mode-provenance.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report))
