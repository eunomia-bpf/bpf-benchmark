import sys, random, json
from types import SimpleNamespace as I
from pathlib import Path
W=Path('/var/tmp/kprog-worktrees/kprog-agenerr66');sys.path.insert(0,str(W/'kprog'))
import verifier_shaping as v
class ISA:
 parse_imm=staticmethod(lambda x:int(x.removeprefix('#'),0))
 branch_target=staticmethod(lambda x:int(x,0))
 reg_const=staticmethod(lambda x:int(x[1:]))
isa=ISA()
def inst(pc,op,*args):return I(addr=pc,mnemonic=op,operands=tuple(args),reloc_symbol=None)
chain=[inst(0,'subs','w8','w22','w13'),inst(4,'b.lo','0x40'),inst(8,'cbz','w13','0x44'),inst(12,'and','w8','w8','#0x3fff')]
v._arm64_counted_region_plan=lambda insns,**kw:list(range(len(insns)))
pred={4:{0},8:{4},12:{8}}
def lower(a=chain,p=pred):return v.arm64_counted_region_plan(a,isa=isa,incoming=set(),predecessors=p)
assert isinstance(lower()[-1],tuple)
alias=list(chain);alias[1]=inst(4,'b.cc','0x40');assert isinstance(lower(alias)[-1],tuple)
assert lower(p={**pred,12:{8,99}})==list(range(4))
bad=list(chain);bad[3]=inst(12,'and','w8','w8','#0x3ffe');assert lower(bad)==list(range(4))
bad=list(chain);bad[0]=inst(0,'subs','w22','w22','w13');assert lower(bad)==list(range(4))
bad=list(chain);bad[1]=inst(4,'b.lo','0xc');assert lower(bad)==list(range(4))
count=0
for mask in [1,3,7,15,31,63,127,255]:
 for c in range(256):
  for length in range(256):
   assert ((c-length)&mask)==(((c&mask)-length)&mask);count+=1
rng=random.Random(63)
for _ in range(100000):
 c=rng.getrandbits(32);length=rng.getrandbits(32);mask=(1<<rng.randrange(1,32))-1
 assert (((c-length)&0xffffffff)&mask)==((((c&mask)-length)&0xffffffff)&mask);count+=1
out={'pattern_cases':6,'modular_identity_cases':count,'status':'passed'}
Path('/workspaces/kprog-raw/agenerr66/check.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
