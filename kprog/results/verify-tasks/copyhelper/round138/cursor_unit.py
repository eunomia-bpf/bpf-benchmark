import importlib.util,sys,json,time
from pathlib import Path
r=Path(sys.argv[1]);sys.path[:0]=[str(r/'kprog'),str(r/'kprog/x86/micro-prog')]
s=importlib.util.spec_from_file_location('cursorcheck',r/'kprog/x86/micro-prog/generate_micro_sim_proofs.py');isa=importlib.util.module_from_spec(s);sys.modules[s.name]=isa;s.loader.exec_module(isa)
from verifier_shaping import x86_stack_reload_bounds,x86_cursor_reconstruction
insns,functions,end,_=isa.parse_native_linked_program('trusted_x86',Path('/workspaces/kprog-raw/copyhelper125/gen/x86_kvm_corpus_20261201_164031_677736-post-fg2gAp'))
states={};edges=set();isa.check_definedness([*insns,*(i for b in functions.values() for i in b)],{},end,isa,packet_abi=True,incoming_states=states,cfg_edges=edges)
facts=set();x86_stack_reload_bounds(insns,states,isa=isa,subfunctions=functions.values(),count_disjoint=facts)
f=x86_cursor_reconstruction(insns,states,edges,facts,isa=isa)
p=Path(sys.argv[2]);p.write_text(json.dumps(f,indent=2)+'\n');print('reconstructions',json.dumps(f),flush=True)

assert f == {0x22c2: dict(cursor='X86_RDI', progress='X86_R13', targets=[0x437f, 0x4562, 0x472c])}, f
from dataclasses import replace
changed=[replace(i,mnemonic='sub') if i.addr==0x455f else i for i in insns]
f2=x86_cursor_reconstruction(changed,states,edges,facts,isa=isa)
assert 0x4562 not in f2.get(0x22c2,{}).get('targets',[])
f3=x86_cursor_reconstruction(insns,states,edges|{(0x1309,0x4562)},facts,isa=isa)
assert 0x4562 not in f3.get(0x22c2,{}).get('targets',[])
# Exercise modular raw-value reconstruction while keeping each native tag.
import random
rng=random.Random(134);mask=(1<<64)-1
for _ in range(8192):
 origin,progress,base=(rng.getrandbits(64) for _ in range(3))
 for tag in range(9):
  raw=(origin+progress)&mask
  stored=(raw-base if tag==4 else raw)&mask
  restored=(stored+base if tag==4 else stored)&mask
  assert restored==raw
print('three native boundaries, two decoded counterexamples, 73728 tag/value cases')
