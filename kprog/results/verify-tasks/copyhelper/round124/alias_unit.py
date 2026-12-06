import sys, importlib.util, json
from pathlib import Path
from dataclasses import replace
from types import SimpleNamespace
root=Path('/var/tmp/kprog-worktrees/kprog-copyhelper124')
sys.path[:0]=[str(root/'kprog'),str(root/'kprog/x86/micro-prog')]
spec=importlib.util.spec_from_file_location('alias_isa',root/'kprog/x86/micro-prog/generate_micro_sim_proofs.py')
isa=importlib.util.module_from_spec(spec);sys.modules[spec.name]=isa;spec.loader.exec_module(isa)
import verifier_shaping as shaping
insns,*_=isa.parse_native_linked_program('trusted_x86',Path('/workspaces/kprog-raw/copyhelper121/gen/x86_kvm_corpus_20261201_164031_677736-post-fg2gAp'))
by={i.addr:i for i in insns};regs=list(dict.fromkeys(v[0] for v in isa.REGS.values()));ri={r:i for i,r in enumerate(regs)}
store,compare=by[0x47ab],by[0x4762]
records=[]
for base,index,expected in [(32,0,False),(31,0,False),(33,0,False),(28,0,True),(40,0,True),(32,8,True),(None,0,False),(False,0,True),(32,None,False)]:
 aliases=[None]*len(regs);constants=[None]*len(regs);tags=[16]*len(regs)
 aliases[ri['X86_RSP']]=0;aliases[ri['X86_RDI']]=base;constants[ri['X86_RCX']]=index
 if index is not None: aliases[ri['X86_RCX']]=False;tags[ri['X86_RCX']]=0
 if base is False: tags[ri['X86_RDI']]=0
 state=SimpleNamespace(aliases=aliases,constants=constants,tags=tags,cell_tags={},pointers={})
 facts=set();shaping.x86_stack_reload_bounds([store,compare],{(0,store.addr):state,(0,compare.addr):state},isa=isa,count_disjoint=facts)
 got=(store.addr,32) in facts
 assert got==expected,(base,index,got,expected)
 records.append(dict(base=base,index=index,disjoint=got))
Path('/workspaces/kprog-raw/copyhelper124/alias-cases.json').write_text(json.dumps(records,indent=2)+'\n')
print('9 native alias-disjointness producer cases passed')
