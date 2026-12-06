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
fact=x86_bounded_pair_relation(main,states,memory,**kwargs)
assert fact is not None,'joint relation'
(R/'selection-relation.json').write_text(json.dumps(fact,indent=2)+'\n')
print(json.dumps(dict(result=True,main_states=fact['flow']['states'],callback_states=fact['callbacks'][0x1089]['flow']['states'],classified_writes=len(fact['aliases']['writes']),reload_path=fact['reload_path'])))

from verifier_shaping import x86_bounded_pair_reloads, append_x86_bounded_pair_cursor, append_x86_bounded_pair_remaining
selected=x86_bounded_pair_reloads(main,states,memory,isa=m)
assert set(selected)=={0x10b0},list(selected)
lines=[]
append_x86_bounded_pair_cursor(lines,next(i for i in main if i.addr==0x10b0),selected[0x10b0],isa=m)
append_x86_bounded_pair_remaining(lines,next(i for i in main if i.addr==0x10c4),0x10b0,isa=m)
(R/'emission.c').write_text('\n'.join(lines)+'\n')
print('selected one cursor/remaining reload pair; original reads and register tag retained')
