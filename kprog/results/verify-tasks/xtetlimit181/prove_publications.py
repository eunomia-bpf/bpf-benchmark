"""Prove native register expressions at every cursor publication corridor.
The input relation and helper memory effects remain separate obligations.
Expressions are equalities of 64-bit values, including native wraparound.
"""
from collections import deque
from pathlib import Path
import hashlib
import json
import subprocess
import sys
root=Path(sys.argv[1]);sys.path.insert(0,str(root/'kprog/x86/micro-prog'))
import generate_micro_sim_proofs as isa
proof_dir=Path('/workspaces/kprog-raw/xtetlimit176/gen/x86_kvm_corpus_20261201_164031_677736-post-13aOPX')
I,_,_=isa.parse_native_link_blob('trusted_x86',proof_dir)
D={i.addr:i for i in I};F={a.addr:b.addr for a,b in zip(I,I[1:])}
MASK=(1<<64)-1
# Coefficients: (base, prior_remaining, decrement, constant), modulo 2^64.
B=(1,0,0,0);R_A=(0,1,MASK,0);EXPECTED=(1,1,MASK,0)
def plus(a,b,scale=1):
    return tuple((x+scale*y)&MASK for x,y in zip(a,b)) if a is not None and b is not None else None
def value(arg,state):
    reg=isa.reg_info(arg)
    if reg:
        expr=state.get(reg[0])
        if reg[1:]==(64,0):return expr
        if expr is not None and expr[:3]==(0,0,0):
            return (0,0,0,(expr[3]>>reg[2])&((1<<reg[1])-1))
        return None
    return (0,0,0,isa.parse_int(arg)&MASK) if isa.is_int(arg) else None
def successors(i):
    out=[] if i.mnemonic in {'ret','jmp'} else [F.get(i.addr)]
    if i.mnemonic.startswith('j') and i.operands and isa.has_direct_branch_target(i.operands[0]):
        out.append(i.reloc_target if i.reloc_target is not None else isa.branch_target(i.operands[0]))
    return [x for x in out if x in D]
def transfer(i,state):
    result=dict(state)
    if i.effects is None:return {}
    for reg,_ in i.effects.writes:result.pop(reg,None)
    if i.mnemonic=='call':
        for reg in ('X86_RAX','X86_RCX','X86_RDX','X86_RSI','X86_RDI','X86_R8','X86_R9','X86_R10','X86_R11'):
            result.pop(reg,None)
        return result
    args=i.operands
    dst=isa.reg_info(args[0]) if args else None
    if not dst:return result
    expr=None
    if i.mnemonic in {'mov','movabs'} and len(args)==2:
        expr=value(args[1],state)
    elif dst[1:]==(64,0) and i.mnemonic in {'add','sub'} and len(args)==2:
        expr=plus(value(args[0],state),value(args[1],state),1 if i.mnemonic=='add' else -1)
    elif dst[1:]==(64,0) and i.mnemonic=='lea' and len(args)==2:
        b,x,s,d=isa.parse_mem_terms(args[1]);expr=(0,0,0,d&MASK)
        if b!='X86_REG_NONE':expr=plus(expr,state.get(b))
        if x!='X86_REG_NONE':expr=plus(expr,state.get(x),1<<s)
    if expr is not None:
        if dst[1:]==(64,0):result[dst[0]]=expr
        elif dst[1:]==(32,0) and expr[:3]==(0,0,0):result[dst[0]]=(0,0,0,expr[3]&0xffffffff)
    return result
summaries=[]
for label,start,endpoints,initial in [
 ('inline',0x9eb,{0xa40,0xa57,0xa72,0xab1},{'X86_R15':B,'X86_RBP':R_A}),
 ('callback',0x2b5d,{0x2bb9,0x2c02,0x2c4d},{'X86_RDI':B,'X86_R8':R_A})]:
    states={start:initial};Q=deque([start]);outside=set();calls=set()
    while Q:
        pc=Q.popleft();i=D[pc]
        if pc in endpoints:continue
        if i.mnemonic=='call':calls.add(i.reloc_symbol or 'unresolved')
        after=transfer(i,states[pc])
        for child in successors(i):
            if not start<=child<=max(endpoints):outside.add(child);continue
            prior=states.get(child)
            joined=after if prior is None else {r:e for r,e in prior.items() if after.get(r)==e}
            if prior is None or prior!=joined:states[child]=joined;Q.append(child)
    stores=[]
    for pc in sorted(endpoints):
        i=D[pc];state=states.get(pc)
        expression=value(i.operands[1],state) if state is not None else None
        stores.append({'pc':hex(pc),'instruction':i.raw,'reached':state is not None,
                       'expression':expression,'equals_base_plus_remaining_minus_decrement':expression==EXPECTED})
    summaries.append({'region':label,'input':initial,'stores':stores,
                      'opaque_helper_calls':sorted(calls),'exits_before_publication':sorted(hex(x) for x in outside),
                      'native_instruction_states':len(states)})
result={'candidate_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip(),
 'proof_object':str(proof_dir/'trusted_x86.proof.o'),
 'proof_sha256':hashlib.sha256((proof_dir/'trusted_x86.proof.o').read_bytes()).hexdigest(),
 'coefficient_order':['base','prior_remaining','decrement','constant'],
 'arithmetic':'modulo 2^64', 'summaries':summaries,
 'remaining_obligations':['establish initial cursor/count relation',
 'prove bounded scalar count subtraction and guard exits',
 'compose callback stack aliases and helper memory effects',
 'retain path qualification through the positive output arm'],
 'new_checker_verdict':False}
p=Path('/workspaces/kprog-raw/xtetlimit181/publication-proof.json');p.write_text(json.dumps(result,indent=2)+'\n')
for s in summaries:
 print(json.dumps({'region':s['region'],'states':s['native_instruction_states'],
 'stores':len(s['stores']),'proved':sum(x['equals_base_plus_remaining_minus_decrement'] for x in s['stores'])}))
