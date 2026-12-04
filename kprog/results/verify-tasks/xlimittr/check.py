import sys,subprocess,json,types
from pathlib import Path
W=Path('/workspaces/repository');R=Path('/workspaces/kprog-raw/xlimittr')
sys.path.insert(0,str(W/'kprog/x86'))
import trusted_specializer as ts
import verifier_shaping as v
old=types.ModuleType('old_shaping')
old.__file__=str(W/'kprog/verifier_shaping.py');sys.modules['old_shaping']=old
exec(subprocess.check_output(['git','-C',str(W),'show','1cf2ba037550d7507f11ce20a6fcd2260204a696:kprog/verifier_shaping.py'],text=True),old.__dict__)
g=ts.gen
p=R/'base/x86_kvm_corpus_20261201_143829_608812-post-KItSY6'
ins,_,_,_=g.parse_native_linked_program('trusted_x86',p)
before=old.x86_scalar_copy_loops(ins,isa=g);after=v.x86_scalar_copy_loops(ins,isa=g)
gain=set(after)-set(before);print('copies',list(map(hex,before)),list(map(hex,after)),flush=True)
assert 0x12ee in gain
assert set(before) <= set(after)
for pc in gain:
 c=after[pc];index=next(n for n,i in enumerate(ins) if i.addr==pc);z=index-1
 while ins[z].mnemonic=='mov':z-=1
 assert ins[z].mnemonic=='xor'
 cases={}
 mutations={
  'counter_overwrite':(index-1,dict(mnemonic='mov',operands=('ecx','1'))),
  'bypass_initialization':(0,dict(mnemonic='jmp',operands=(hex(ins[z+1].addr),))),
  'wrong_backedge':(index+len(c[0])-1,dict(mnemonic='je')),
  'wide_limit':(index,dict(operands=(ins[index].operands[0],'0x1000'))),
 }
 for name,(n,change) in mutations.items():
  candidate=list(ins);candidate[n]=g.replace(candidate[n],**change)
  assert pc not in v.x86_scalar_copy_loops(candidate,isa=g),(pc,name)
  cases[name]='original representation'
 print(hex(pc),cases,flush=True)
(R/'check.json').write_text(json.dumps(dict(before=list(map(hex,before)),after=list(map(hex,after)),gain=list(map(hex,gain)),cases=cases),indent=2))
