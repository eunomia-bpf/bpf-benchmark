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
results=[]
for kind,start,stop,regs,operand,fields,storepcs,mem in [
 ('main',0xf38,0xf73,('X86_R15','X86_R12','X86_R13','X86_RBP'),'DWORD PTR [rsp+0x68]',{'base':-232,'cursor':-200,'remaining':-192},{0xfce,0xfe5,0x1000,0x103f},memory),
 ('callback',0x4b46,0x4b86,('X86_R8','X86_RDI','X86_RBP','X86_R15'),'DWORD PTR [rbx+0x38]',{'base':16,'cursor':48,'remaining':56},{0x4be8,0x4c31,0x4c7c},{'location':callback_location})]:
 full=main if kind=='main' else next(b for b in functions.values() if any(i.addr==start for i in b))
 fragment=[i for i in full if start<=i.addr<=stop]
 update=x86_bounded_pair_update(fragment,isa=m,cursor=regs[0],base=regs[1],remaining=regs[2],name=regs[3],remaining_operand=operand,bound=4096)
 commits=x86_bounded_pair_commits(full,update,storepcs,isa=m)
 assert commits is not None
 boundary=x86_bounded_pair_boundary(full,update,commits,fields,mem,isa=m)
 assert boundary is not None,(kind,'boundary')
 negative=[]
 # The conditional arithmetic and register-transport checks are unchanged
 # by a redirected store. Field identity must reject it independently.
 pc=min(storepcs)
 old=next(i for i in full if i.addr==pc)
 redirected=old.operands[0].replace('0x60','0x58') if kind=='main' else old.operands[0].replace('0x30','0x28')
 changed=[replace(i,operands=[redirected,i.operands[1]]) if i.addr==pc else i for i in full]
 transport=x86_bounded_pair_commits(changed,update,storepcs,isa=m)
 assert transport is not None
 assert x86_bounded_pair_boundary(changed,update,transport,fields,mem,isa=m) is None
 negative.append(dict(pc=hex(pc),case='redirected cursor destination',conditional_transport=True,boundary=False))
 for binding in boundary['inputs']:
  pc=binding['definitions'][0]
  original=next(i for i in full if i.addr==pc)
  wrong='QWORD PTR [rsp+0x58]' if kind=='main' else 'QWORD PTR [rbx+0x28]'
  changed=[replace(i,operands=[i.operands[0],wrong]) if i.addr==pc else i for i in full]
  assert x86_bounded_pair_boundary(changed,update,commits,fields,mem,isa=m) is None
  negative.append(dict(pc=hex(pc),case='different input field',boundary=False))
  assert x86_bounded_pair_boundary(full,update,commits,fields,mem,isa=m,incoming={original.end_addr}) is None
  negative.append(dict(pc=hex(pc),case='unresolved field-load entry',boundary=False))
 wrongfields={**fields,'remaining':fields['cursor']+4}
 assert x86_bounded_pair_boundary(full,update,commits,wrongfields,mem,isa=m) is None
 negative.append(dict(case='overlapping fields',boundary=False))
 results.append(dict(kind=kind,boundary=boundary,negative=negative))
out=dict(proof_object_sha256=hashlib.sha256((O/'trusted_x86.proof.o').read_bytes()).hexdigest(),fragments=results,negative_cases=sum(len(r['negative']) for r in results))
(R/'boundary-checks.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(dict(fragments=len(results),input_bindings=sum(len(r['boundary']['inputs']) for r in results),negative_cases=out['negative_cases'])))
