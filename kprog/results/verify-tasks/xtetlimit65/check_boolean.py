"""Low-byte Boolean provenance at the native indexed result publication."""
from pathlib import Path
import collections
import json
import sys
import os
WORK=Path(os.environ.get('KPROG_PROOF_ROOT','/workspaces/repository'))
sys.path[:0]=[str(WORK/'kprog/x86/micro-prog'),str(WORK/'kprog')]
import generate_micro_sim_proofs as isa
from helper_abi import helper_prototypes
PROOF=Path('/workspaces/kprog-raw/xtetlimit59/gen/x86_kvm_corpus_20261201_164031_677736-post-13aOPX')
insns,end,_=isa.parse_native_link_blob('trusted_x86',PROOF)
D={i.addr:i for i in insns};F={a.addr:b.addr for a,b in zip(insns,insns[1:])}

def reg(op):
    parsed=isa.reg_info(op)
    return parsed[0] if parsed and parsed[2]==0 else None

todo=collections.deque([(0x165b,frozenset())]);before={}
while todo:
    pc,known=todo.popleft()
    if pc in before:
        merged=before[pc]&known
        if merged==before[pc]:continue
        known=merged
    before[pc]=known
    if pc in (0x2137,0x289b,end):continue
    i=D[pc];old=known;known=set(known)
    known.difference_update(r for r,mask in i.effects.writes if mask&255)
    if i.mnemonic=='call':
        assert i.reloc_symbol in helper_prototypes()
        known.difference_update(('X86_RAX','X86_RCX','X86_RDX','X86_RSI',
                                'X86_RDI','X86_R8','X86_R9','X86_R10','X86_R11'))
    if i.operands:
        dst=reg(i.operands[0])
        if dst and i.mnemonic.startswith('set'):known.add(dst)
        if dst and len(i.operands)==2:
            src=i.operands[1];sr=reg(src)
            imm=isa.parse_int(src) if isa.is_int(src) else None
            if i.mnemonic in ('mov','movzx') and (sr in old or imm in (0,1)):
                known.add(dst)
            if i.mnemonic=='xor' and (i.operands[0]==src or (dst in old and (sr in old or imm in (0,1)))):
                known.add(dst)
            if i.mnemonic in ('and','or') and dst in old and (sr in old or imm in (0,1)):
                known.add(dst)
    if i.mnemonic=='ret':continue
    if i.mnemonic.startswith('j'):
        assert isa.has_direct_branch_target(i.operands[0])
        target=i.reloc_target if i.reloc_target is not None else isa.branch_target(i.operands[0])
        children=[target] if i.mnemonic=='jmp' else [F[pc],target]
    else:children=[F.get(pc,end)]
    todo.extend((child,frozenset(known)) for child in children)

# The store reads full EAX; MOVZX binds its full-width value to this low byte.
producer=D[0x1d2c]
assert producer.mnemonic=='movzx' and producer.operands==('eax','bpl')
assert 'X86_RBP' in before[0x1d2c]
assert 'X86_RAX' in before[0x1d30]
definitions=[dict(P=hex(pc),instruction=D[pc].raw)
             for pc in sorted(before) if dict(D[pc].effects.writes).get('X86_RBP',0)&255]
report=dict(states=len(before),publication='P0x1d30',producer='P0x1d2c',
    result_interval=[0,1],low_byte_bound_before_movzx=True,reachable_rbp_definitions=definitions,
    scope='Conservative direct CFG and image-bound register effects, Boolean low-byte provenance. MOVZX at P0x1d2c makes the published EAX value fully Boolean; memory-loaded values contribute no Boolean facts.')
Path('/workspaces/kprog-raw/xtetlimit65/boolean-provenance.json').write_text(json.dumps(report,indent=2)+'\n')
print('Boolean publication proven',report['publication'],'states',len(before),'RBP definitions',len(definitions))
