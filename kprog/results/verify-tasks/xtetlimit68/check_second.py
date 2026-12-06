"""Check fold recognition and reject changed premises on the retained native input."""
import json, os, sys
from pathlib import Path
from dataclasses import replace
W=Path(os.environ['KPROG_PROOF_ROOT'])
sys.path[:0]=[str(W/'kprog/x86/micro-prog'),str(W/'kprog')]
import generate_micro_sim_proofs as isa
from x86_boolean_reduction import boolean_result_fold
P=Path('/workspaces/kprog-raw/xtetlimit66/gen/x86_kvm_corpus_20261201_164031_677736-post-13aOPX')
I,end,_=isa.parse_native_link_blob('trusted_x86',P)
S={};isa.check_definedness(I,{},end,isa,packet_abi=False,incoming_states=S)
bounds=isa.indexed_loop_values(I)
def match(body, indices=bounds, states=S):
    return boolean_result_fold(body,states,indices,isa,end)


def match_second(body, states=S):
    return boolean_result_fold(body,states,bounds,isa,end,unrolled=True)
fact=match_second(I)
assert fact is not None
cases={}
def changed(pc, **kw):
    return [replace(i,**kw) if i.addr==pc else i for i in I]
def reject(name, body):
    assert match_second(body) is None, name
    cases[name]='ordinary lowering retained'
reject('initializer_identity', changed(0x21dd,operands=('rdx','0x100000000')))
reject('initializer_mode', changed(0x21d7,operands=('r13d','0x5')))
reject('full_width_publication', changed(0x2277,mnemonic='mov',operands=('esi','edi')))
reject('Boolean_publication', changed(0x2274,mnemonic='or',operands=('dil','0x2')))
reject('publication_order', changed(0x22c2,operands=('DWORD PTR [rsp+0x48]','esi')))
reject('fill_extent', changed(0x2215,operands=('rdx','[rax*4+0x8]')))
reject('fill_zero', changed(0x2222,mnemonic='mov',operands=('esi','0x1')))
reject('fill_clamp', changed(0x2208,operands=('rax','0x4')))
reject('fill_entry', changed(0x220c,operands=('2215 <changed>',)))
reject('local_call_entry', changed(0x0,mnemonic='call',operands=('234d <changed>',)))
reject('reduction_operator', changed(0x2367,mnemonic='or'))
reject('mode_stability', changed(0x2233,mnemonic='xor',operands=('r13d','r13d'),effects=replace(next(i.effects for i in I if i.addr==0x2233),writes=(('X86_R13',(1<<64)-1),))))
reject('closed_lifetime_read', changed(0x2244,operands=('esi','DWORD PTR [rsp+0x40]')))
last=next(i for i in I if i.addr==0x2373)
reject('temporary_liveness',changed(last.addr,effects=replace(last.effects,reads=(('X86_RSI',(1<<64)-1),))))
assert match_second(I,{}) is None
cases['stack_alias_evidence']='ordinary lowering retained'
from itertools import product
checks=0
for mode in (False,True):
    for n in range(5):
        for values in product((0,1),repeat=n):
            lanes=[int(mode)]*4
            acc=3 if mode else 0
            for j,v in enumerate(values):
                lanes[j]=v
                old=acc&1
                acc=(acc&2)|((old&v)|((old^v)&((acc>>1)^1)))
            expected=int(all(lanes)) if mode else int(any(lanes))
            assert acc&1==expected
            checks+=1
    for n in range(1,5):
        lanes=[int(mode)]*4;lanes[:n]=[0]*n
        assert (int(all(lanes)) if mode else int(any(lanes)))==0
        checks+=1
print(json.dumps(dict(fold=fact,negative_cases=cases,algebra_cases=checks),indent=2))
