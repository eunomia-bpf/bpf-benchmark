"""Collect the existing native definedness analysis at reduction boundaries."""
from pathlib import Path
import json
import collections
import sys
import os
WORK = Path(os.environ.get('KPROG_PROOF_ROOT','/workspaces/repository'))
sys.path[:0] = [str(WORK/'kprog/x86/micro-prog'),str(WORK/'kprog')]
import generate_micro_sim_proofs as isa
from x86_abi import check_definedness
PROOF = Path('/workspaces/kprog-raw/xtetlimit59/gen/x86_kvm_corpus_20261201_164031_677736-post-13aOPX')
insns,end,_=isa.parse_native_link_blob('trusted_x86',PROOF)
states={}
extent=check_definedness(insns,{},end,isa,packet_abi=False,incoming_states=states)
registers=(*dict.fromkeys(r[0] for r in isa.REGS.values()),'X86_XMM0')
selected={0x165b,0x16e4,0x182a,0x183a,0x1d04,0x1d30,0x2137,0x2147}
rows=[]
for (context,pc),state in states.items():
    if pc not in selected:continue
    rows.append(dict(P=hex(pc),context=str(context),aliases={r:str(state.aliases[n]) for n,r in enumerate(registers)},
        constants={r:state.constants[n] for n,r in enumerate(registers)},tags={r:state.tags[n] for n,r in enumerate(registers)}))
by_addr={i.addr:i for i in insns}
following={a.addr:b.addr for a,b in zip(insns,insns[1:])}
pending=[0x1d30];live_pcs=set()
while pending:
    pc=pending.pop()
    if pc in live_pcs:continue
    live_pcs.add(pc)
    if pc==0x2137:continue
    i=by_addr[pc]
    if i.mnemonic.startswith('j'):
        assert isa.has_direct_branch_target(i.operands[0])
        target=i.reloc_target if i.reloc_target is not None else isa.branch_target(i.operands[0])
        pending.append(target)
        if i.mnemonic!='jmp':pending.append(following[pc])
    elif i.mnemonic!='ret':pending.append(following[pc])

accesses=[];helper_stack_arguments=[]
for (context,pc),state in states.items():
    if pc not in live_pcs or pc==0x2137:continue
    i=by_addr[pc]
    for op in i.operands:
        if not isa.is_mem(op) or i.mnemonic=='lea':continue
        base,index,scale,off=isa.parse_mem_terms(op)
        if base=='X86_REG_NONE':continue
        n=registers.index(base);alias=state.aliases[n];tag=state.tags[n]
        if type(alias) is int or tag & (1<<4):
            accesses.append(dict(P=hex(pc),instruction=i.raw,operand=op,
                stack_base=str(alias),index=index,scale=scale,offset=off,
                absolute=alias+off if type(alias) is int and index=='X86_REG_NONE' else None,
                tags=tag))
    if i.mnemonic=='call':
        for r in ('X86_RDI','X86_RSI','X86_RDX','X86_RCX','X86_R8','X86_R9'):
            n=registers.index(r);alias=state.aliases[n]
            if type(alias) is int:
                helper_stack_arguments.append(dict(P=hex(pc),helper=i.reloc_symbol,
                    argument=r,absolute=alias))
report=dict(stack_extent=extent,state_count=len(states),selected=rows,
    result_lifetime_instruction_count=len(live_pcs),stack_accesses=accesses,
    helper_stack_arguments=helper_stack_arguments,
    scope='Existing source definedness aliases and possible stack tags, direct CFG from the indexed result store to final reduction entry; helper effects require their ABI and recorded map shapes.')
Path('/workspaces/kprog-raw/xtetlimit65/native-context.json').write_text(json.dumps(report,indent=2)+'\n')
print('states',len(states),'stack extent',extent,'selected',len(rows))
