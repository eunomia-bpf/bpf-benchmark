"""Zero provenance of the native index on entry to the first result store."""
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
D={i.addr:i for i in insns}; F={a.addr:b.addr for a,b in zip(insns,insns[1:])}

def reg(op):
    value=isa.reg_info(op)
    return value[0] if value and value[1:] in ((32,0),(64,0)) else None

def extent(op):
    if not isa.is_mem(op):return None
    base,index,_,off=isa.parse_mem_terms(op)
    if base!='X86_RSP' or index!='X86_REG_NONE':return None
    width=isa.operand_width(op)
    if width not in (8,16,32,64,128):raise ValueError('unknown memory width')
    return frozenset(range(off,off+width//8))

todo=collections.deque([(0x16dd,frozenset(),frozenset())]); before={}; final=[]
while todo:
    pc,regs,zero_bytes=todo.popleft()
    if pc in before:
        old_regs,old_bytes=before[pc]
        merged=(regs & old_regs,zero_bytes & old_bytes)
        if merged==(old_regs,old_bytes):continue
        regs,zero_bytes=merged
    before[pc]=(regs,zero_bytes)
    if pc==0x1d30:continue
    if pc in (0x2137,0x289b,end):continue
    i=D[pc]; old_regs=regs; old_bytes=zero_bytes
    regs=set(regs);zero_bytes=set(zero_bytes)
    regs.difference_update(r for r,mask in i.effects.writes if mask)
    if i.mnemonic=='call':
        assert i.reloc_symbol in helper_prototypes()
        regs.difference_update(('X86_RAX','X86_RCX','X86_RDX','X86_RSI',
                               'X86_RDI','X86_R8','X86_R9','X86_R10','X86_R11'))
    if i.operands:
        dst=i.operands[0];dstbytes=extent(dst)
        if dstbytes and i.mnemonic not in ('cmp','test','lea'):
            zero_bytes.difference_update(dstbytes)
    if i.mnemonic=='xor' and len(i.operands)==2 and i.operands[0]==i.operands[1] and reg(i.operands[0]):
        regs.add(reg(i.operands[0]))
    if i.mnemonic=='mov' and len(i.operands)==2:
        dst,src=i.operands;dr,sr=reg(dst),reg(src);sb=extent(src);db=extent(dst)
        is_zero=(sr in old_regs or (isa.is_int(src) and isa.parse_int(src)==0)
                 or (sb is not None and sb <= old_bytes))
        if dr and is_zero:regs.add(dr)
        if db and is_zero:zero_bytes.update(db)
    if i.mnemonic=='ret':continue
    if i.mnemonic.startswith('j'):
        assert isa.has_direct_branch_target(i.operands[0])
        target=i.reloc_target if i.reloc_target is not None else isa.branch_target(i.operands[0])
        children=[target] if i.mnemonic=='jmp' else [F[pc],target]
    else:children=[F.get(pc,end)]
    todo.extend((child,frozenset(regs),frozenset(zero_bytes)) for child in children)

first_zero='X86_RBX' in before[0x1d30][0]
assert first_zero
q=[0x1d30];live=set();index_writes=[]
while q:
    pc=q.pop()
    if pc in live or pc==0x2137:continue
    live.add(pc);i=D[pc]
    if dict(i.effects.writes).get('X86_RBX',0):index_writes.append(i)
    if i.mnemonic.startswith('j'):
        q.append(isa.branch_target(i.operands[0]))
        if i.mnemonic!='jmp':q.append(F[pc])
    elif i.mnemonic!='ret':q.append(F[pc])
assert len(index_writes)==1
inc=index_writes[0]
assert inc.addr==F[0x1d30] and inc.mnemonic=='add' and inc.operands==('rbx','0x4')
limit_cases=[]
for length in [0,1,2,3,4,5,0xfffffffe,0xffffffff]:
    if length==0:limit=0
    else:
        count=min(length,4)
        count=(count-1)&((1<<64)-1)
        if count>=3:count=3
        limit=4*count+4
    assert limit==4*min(length,4)
    limit_cases.append(dict(length=length,byte_limit=limit))
report=dict(first_store='P0x1d30',initial_index_zero=first_zero,
    zero_provenance_states=len(before),index_writes_after_first_store=[dict(P=hex(i.addr),instruction=i.raw) for i in index_writes],
    limit_cases=limit_cases,
    scope='Register and direct-stack zero provenance with helper caller-saved clobbers; native index definitions through the result-store loop. Indirect memory writes retain their separate alias obligation.')
report['first_store_prefix_addresses']=[hex(pc) for pc in sorted(before)]
report['result_loop_addresses']=[hex(pc) for pc in sorted(live)]
Path('/workspaces/kprog-raw/xtetlimit65/first-index.json').write_text(json.dumps(report,indent=2)+'\n')
print('first index zero',first_zero,'provenance states',len(before),'loop index writes',len(index_writes))
