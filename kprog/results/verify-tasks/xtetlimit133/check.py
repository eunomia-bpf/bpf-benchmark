import importlib.util,pickle,json,random
from pathlib import Path
from dataclasses import replace
W=Path('/var/tmp/kprog-worktrees/kprog-xtetlimit133'); R=Path('/workspaces/kprog-raw/xtetlimit133')
spec=importlib.util.spec_from_file_location('adapter',W/'kprog/x86/trusted_specializer.py');a=importlib.util.module_from_spec(spec);spec.loader.exec_module(a)
ii,ss=pickle.loads(Path('/var/tmp/kprog-tmp/xtetlimit133/analysis.pkl').read_bytes())
regs=(*dict.fromkeys(r[0] for r in a.gen.REGS.values()),'X86_XMM0')
_,_,end,_=a.gen.parse_native_linked_program('trusted_x86',Path('/workspaces/kprog-raw/xtetlimit126/gen/x86_kvm_corpus_20261201_164031_677736-post-13aOPX'))
iv=a.gen.indexed_loop_values(ii)
def fold(ins=ii,states=ss):return a.gen.boolean_result_fold(ins,states,iv,isa=a.gen,exit_addr=end)
f=fold();assert f and f['frame_restore_tags'][0x20cb]==65
checks=[]
for tag in (0,1,64,1|16,1|2,511):
 changed={}
 for key,s in ss.items():
  if key[1]==0x16ed:
   tags=list(s.tags);tags[regs.index('X86_RDX')]=tag;s=replace(s,tags=tuple(tags))
  changed[key]=s
 fact=fold(states=changed)
 assert fact is None or 0x20cb not in fact['frame_restore_tags'],tag
 checks.append(dict(writer_tag=tag,selected=False))
for operand in ('edx','dx'):
 ins=[replace(i,operands=(i.operands[0],operand)) if i.addr==0x16ed else i for i in ii]
 fact=fold(ins=ins);assert fact is None or 0x20cb not in fact['frame_restore_tags'];checks.append(dict(source=operand,selected=False))
changed={k:v for k,v in ss.items() if k[1]!=0x16ed};fact=fold(states=changed);assert fact is None or 0x20cb not in fact['frame_restore_tags'];checks.append(dict(writer_context='missing',selected=False))
ins=[replace(i,reloc_symbol='symbol') if i.addr==0x16ed else i for i in ii];fact=fold(ins=ins);assert fact is None or 0x20cb not in fact['frame_restore_tags'];checks.append(dict(relocation=True,selected=False))
rand=random.Random(133);cases=0
for tag in (6,9):
 for value in [0,1,(1<<64)-1,1<<63]+[rand.getrandbits(64) for _ in range(1024)]:
  old=(value,0 if tag==9 else tag);new=(value,tag&6);assert old==new;cases+=1
render=Path('/var/tmp/kprog-tmp/xtetlimit133/render.c').read_text();route=render.split('x86_l_20cb:',1)[1].split('x86_l_',1)[0]
assert '__tag & X86_SIM_TAG_MAP_VALUE' in route and 'STACK_MATERIALIZE' not in route
out=dict(selected={hex(k):v for k,v in f['frame_restore_tags'].items()},guard_cases=checks,differential_cases=cases,measured_route=route)
(R/'unit-summary.json').write_text(json.dumps(out,indent=2)+'\n');print('guard cases',len(checks),'representation cases',cases,'selected restores',len(f['frame_restore_tags']))
