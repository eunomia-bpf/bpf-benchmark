"""Source-bound field inputs and commit destinations for the retained native object."""
import hashlib, importlib.util, json, sys
from pathlib import Path
from dataclasses import replace
W=Path('/var/tmp/kprog-worktrees/kprog-copyhelper168')
R=Path('/workspaces/kprog-raw/copyhelper168')
sys.path[:0]=[str(W/'kprog'),str(W/'kprog/x86/micro-prog')]
spec=importlib.util.spec_from_file_location('boundary_isa',W/'kprog/x86/micro-prog/generate_micro_sim_proofs.py')
m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
from verifier_shaping import x86_stack_reload_bounds, x86_bounded_pair_update, x86_bounded_pair_commits, x86_bounded_pair_boundary
O=Path('/workspaces/kprog-raw/copyhelper158/gen/x86_kvm_corpus_20261201_164031_677736-post-fg2gAp')
main,functions,end,_=m.parse_native_linked_program('trusted_x86',O)
states,edges={},set()
m.check_definedness([*main,*(i for body in functions.values() for i in body)],{},end,m,packet_abi=False,incoming_states=states,cfg_edges=edges)
memory={};x86_stack_reload_bounds(main,states,isa=m,subfunctions=functions.values(),scalar_memory=memory)
summary=memory['callback_effects'](0x1089)
assert summary is not None
# Use the callback's already computed context provenance, independent of the
# instruction's memory spelling. A non-singleton or unknown identity fails.
def callback_location(i,operand):
 b,ix,scale,off=m.parse_mem_terms(operand)
 if ix!='X86_REG_NONE':return None
 roots=summary['facts'].get(i.addr,{}).get(b)
 if roots is None or len(roots)!=1:return None
 kind,start=next(iter(roots))
 return start+off if kind=='context' else False if kind=='external' else None

from verifier_shaping import x86_bounded_pair_relation
kwargs=dict(fields={'base':-232,'cursor':-200,'remaining':-192},
 initializer_store=0xc35,
 update_spec=dict(start=0xf38,end=0xf73,cursor='X86_R15',base='X86_R12',remaining='X86_R13',name='X86_RBP',remaining_operand='DWORD PTR [rsp+0x68]'),
 cursor_stores={0xfce,0xfe5,0x1000,0x103f},cursor_reload=0x10b0,remaining_reload=0x10c4,
 callbacks={0x1089:dict(fields={'base':16,'cursor':48,'remaining':56},cursor_stores={0x4be8,0x4c31,0x4c7c},
 update=dict(start=0x4b46,end=0x4b86,cursor='X86_R8',base='X86_RDI',remaining='X86_RBP',name='X86_R15',remaining_operand='DWORD PTR [rbx+0x38]'))},isa=m)

import copy
cases=[]
def rejected(name,body=main,**changes):
 args={k:copy.deepcopy(v) for k,v in kwargs.items() if k!='isa'};args['isa']=m;args.update(changes)
 assert x86_bounded_pair_relation(body,states,memory,**args) is None,name
 cases.append(name)
rejected('missing callback preservation',callbacks={})
cb=copy.deepcopy(kwargs['callbacks']);cb[0x1089]['fields']['remaining']=60
rejected('different callback field',callbacks=cb)
rejected('different initializer store',initializer_store=0xc39)
rejected('different remaining reload',remaining_reload=0x10ca)
rejected('different cursor reload',cursor_reload=0x10fb)
rejected('external cursor reload entry',incoming={0x10b0})
rejected('external remaining reload entry',incoming={0x10c4})
rejected('missing cursor commit',cursor_stores=kwargs['cursor_stores']-{0xfce})
for name,pc,operand in [('different base input',0xf25,'QWORD PTR [rsp+0x58]'),('different cursor input',0xf2a,'QWORD PTR [rsp+0x58]'),('different remaining width',0xf33,'QWORD PTR [rsp+0x68]')]:
 body=[replace(i,operands=[i.operands[0],operand]) if i.addr==pc else i for i in main]
 rejected(name,body=body)
body=[replace(i,operands=['QWORD PTR [rsp+0x58]',i.operands[1]]) if i.addr==0xfce else i for i in main]
rejected('redirected cursor commit',body=body)
from verifier_shaping import x86_bounded_pair_reloads
assert not x86_bounded_pair_reloads(main,states,memory,isa=m,incoming={0x10b0})
cases.append('selector external entry')
(R/'relation-negative-checks.json').write_text(json.dumps(dict(cases=cases,count=len(cases)),indent=2)+'\n')
print(json.dumps(dict(rejected_cases=len(cases))))
