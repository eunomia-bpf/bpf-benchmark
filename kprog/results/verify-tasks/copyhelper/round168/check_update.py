import importlib.util,json,sys
from pathlib import Path
from dataclasses import replace
import hashlib
W=Path('/var/tmp/kprog-worktrees/kprog-copyhelper168')
sys.path[:0]=[str(W/'kprog'),str(W/'kprog/x86/micro-prog')]
spec=importlib.util.spec_from_file_location('pair_isa',W/'kprog/x86/micro-prog/generate_micro_sim_proofs.py')
m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
from verifier_shaping import x86_bounded_pair_update, x86_bounded_pair_commits, x86_bounded_pair_flow
P=Path('/workspaces/kprog-raw/copyhelper159')
O=Path('/workspaces/kprog-raw/copyhelper158/gen/x86_kvm_corpus_20261201_164031_677736-post-fg2gAp')
main,functions,end,_=m.parse_native_linked_program('trusted_x86',O)
all_insns=main+[i for body in functions.values() for i in body]
results=[]
for kind,file,start,end,regs,operand in [
 ('main','native-instructions.json',0xf38,0xf73,('X86_R15','X86_R12','X86_R13','X86_RBP'),'DWORD PTR [rsp+0x68]'),
 ('callback','native-functions.json',0x4b46,0x4b86,('X86_R8','X86_RDI','X86_RBP','X86_R15'),'DWORD PTR [rbx+0x38]')]:
 raw=json.loads((P/file).read_text())
 body=[i for i in all_insns if start<=i.addr<=end]
 expected=[(int(i['pc'],16),i['op'],tuple(i['args'])) for i in raw if start<=int(i['pc'],16)<=end]
 assert [(i.addr,i.mnemonic,tuple(i.operands)) for i in body]==expected
 kwargs=dict(isa=m,cursor=regs[0],base=regs[1],remaining=regs[2],name=regs[3],remaining_operand=operand,bound=4096)
 proof=x86_bounded_pair_update(body,**kwargs)
 assert proof is not None,kind
 commits={0xfce,0xfe5,0x1000,0x103f} if kind=='main' else {0x4be8,0x4c31,0x4c7c}
 full=main if kind=='main' else next(body for body in functions.values() if any(i.addr==start for i in body))
 transport=x86_bounded_pair_commits(full,proof,commits,isa=m)
 assert transport is not None,kind
 if kind=='callback':
  flow=x86_bounded_pair_flow(full,proof,transport,isa=m)
  assert flow is not None
 else:
  flow=x86_bounded_pair_flow(full,proof,transport,isa=m,initializer={'remaining_store':0xc35},target=0x10b0,callbacks={0x1089})
  assert flow is not None
  assert x86_bounded_pair_flow(full,proof,transport,isa=m,initializer={'remaining_store':0xc39},target=0x10b0,callbacks={0x1089}) is not None
 assert x86_bounded_pair_commits(full,proof,commits-{min(commits)},isa=m) is None
 changed=[replace(i,operands=[i.operands[0],'rax']) if i.addr==min(commits) else i for i in full]
 assert x86_bounded_pair_commits(changed,proof,commits,isa=m) is None
 negative=[]
 for pc,op,args in ([ (0xf5f,'mov',['DWORD PTR [rsp+0x68]','esi']), (0xf63,'add',['r15','rsi']), (0xf52,'sub',['r15d','r12d']), (0xf5a,'mov',['edi','ebp']) ] if kind=='main' else [ (0x4b6e,'mov',['DWORD PTR [rbx+0x38]','r9d']), (0x4b76,'add',['r8','r9']), (0x4b46,'sub',['r8d','edi']), (0x4b69,'mov',['eax','r15d']) ]):
  mutated=[replace(i,mnemonic=op,operands=args) if i.addr==pc else i for i in body]
  assert x86_bounded_pair_update(mutated,**kwargs) is None,(kind,hex(pc))
  negative.append(hex(pc))
 assert x86_bounded_pair_update(body,**kwargs,incoming={body[1].addr}) is None
 gap=body[:2]+body[3:]
 assert x86_bounded_pair_update(gap,**kwargs) is None
 results.append(dict(kind=kind,proof=proof,transport=transport,flow=flow,rejected_mutations=negative,entry_gap_negatives=2,proof_object_sha256=hashlib.sha256((O/'trusted_x86.proof.o').read_bytes()).hexdigest()))
Path('/workspaces/kprog-raw/copyhelper168/update-checks.json').write_text(json.dumps(results,indent=2)+'\n')
print(json.dumps(dict(fragments=len(results),affine_regions=sum(x['proof']['affine_regions'] for x in results),negative_cases=sum(len(x['rejected_mutations']) for x in results))))
