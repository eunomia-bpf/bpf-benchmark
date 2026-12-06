"""Check fold recognition and reject changed premises on the retained native input."""
import json, os, sys
from pathlib import Path
from dataclasses import replace
W=Path(os.environ['KPROG_PROOF_ROOT'])
sys.path[:0]=[str(W/'kprog/x86/micro-prog'),str(W/'kprog')]
import generate_micro_sim_proofs as isa
from x86_boolean_reduction import boolean_result_fold
P=Path('/workspaces/kprog-raw/xtetlimit59/gen/x86_kvm_corpus_20261201_164031_677736-post-13aOPX')
I,end,_=isa.parse_native_link_blob('trusted_x86',P)
S={};isa.check_definedness(I,{},end,isa,packet_abi=False,incoming_states=S)
bounds=isa.indexed_loop_values(I)
def match(body, indices=bounds, states=S):
    return boolean_result_fold(body,states,indices,isa,end)
fact=match(I)
assert fact is not None
cases={}
def changed(pc, **kw):
    return [replace(i,**kw) if i.addr==pc else i for i in I]
def reject(name,body):
    assert match(body) is None, name
    cases[name]='ordinary lowering retained'
reject('initializer_identity',changed(0x1665,operands=('rsi','0x100000000')))
reject('Boolean_publication_bound',changed(0x2130,mnemonic='mov',operands=('bpl','0x2')))
reject('local_call_entry',changed(0x0,mnemonic='call',operands=('2137 <changed>',)))
reject('mode_partial_alias',changed(0x16e4,operands=('BYTE PTR [rsp+0x5]','dil')))
reject('publication_producer',changed(0x1d2c,operands=('eax','ebp')))
reject('ordered_unique_indices',changed(0x1d34,operands=('rbx','0x0')))
reject('mode_provenance',changed(0x16e4,operands=('DWORD PTR [rsp+0x4]','edx')))
reject('closed_result_lifetime',changed(0x1f23,operands=('r12d','DWORD PTR [rsp+0x40]')))
reject('reduction_operator',changed(0x214c,mnemonic='or'))
reject('reduction_entry',changed(0x214a,operands=('213b <changed>',)))
last=next(i for i in I if i.addr==0x215c)
reject('temporary_liveness',changed(last.addr,effects=replace(last.effects,reads=(('X86_RSI',(1<<64)-1),))))
assert match(I,{}) is None
cases['finite_index_bounds']='ordinary lowering retained'
assert match(I,states={}) is None
cases['stack_alias_evidence']='ordinary lowering retained'
report=dict(fold=fact,definedness_states=len(S),negative_cases=cases)
print(json.dumps(report,indent=2))
