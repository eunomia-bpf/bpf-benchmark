import sys, json, random
from types import SimpleNamespace as NS
from pathlib import Path
sys.path.insert(0, '/var/tmp/kprog-worktrees/kprog-xtetlimit74/kprog/x86/micro-prog')
import generate_micro_sim_proofs as isa
from x86_boolean_reduction import shifted_subtractions
spec=[('shl',('ebx','0x2')),('sub',('ebp','ebx')),('and',('ebx','0x1c')),('add',('ebx','r15d')),('add',('ebp','0xfffffff4'))]
def insns():
 return [NS(addr=i+100,end_addr=i+101,mnemonic=m,operands=o,reloc_symbol=None,reloc_target=None,locked=False,effects=NS(flags_read=0,flags_written=0x8d5)) for i,(m,o) in enumerate(spec)]
regs=(*dict.fromkeys(r[0] for r in isa.REGS.values()), 'X86_XMM0')
states={(0,100):NS(tags=(1,)*len(regs))}
def recognize(seq=None, incoming=(), source=states):
 return shifted_subtractions(insns() if seq is None else seq, source, isa=isa,incoming=set(incoming))
assert recognize()=={100:('X86_RBX','X86_RBP',101,102)}
checks=1
for pc in range(101,105):
 assert not recognize(incoming=(pc,));checks+=1
for pc in range(101,105):
 seq=insns()+[NS(addr=200,end_addr=201,mnemonic='jmp',operands=(hex(pc),),reloc_symbol=None,reloc_target=None,locked=False,effects=NS(flags_read=0,flags_written=0))]
 assert not recognize(seq);checks+=1
for k in range(5):
 seq=insns();seq[k].effects.flags_read=1;assert not recognize(seq);checks+=1
seq=insns();seq[4].effects.flags_written=0;assert not recognize(seq);checks+=1
seq=insns();seq[3].operands=('ebx','ebp');assert not recognize(seq);checks+=1
for reg in ('X86_RBX','X86_RBP'):
 tags=list((1,)*len(regs));tags[regs.index(reg)]=16
 assert not recognize(source={(0,100):NS(tags=tags)});checks+=1
assert not recognize(source={});checks+=1
rng=random.Random(74);mask=(1<<32)-1
values=[0,1,2,3,4,5,7,8,0x3fffffff,0x40000000,0x7fffffff,0x80000000,mask]+[rng.getrandbits(32) for _ in range(2000)]
n=0
for c in values:
 for d in values[:13]:
  for advance in (0,1,mask,0x80000000):
   shifted=(c<<2)&mask
   native_d=(d-shifted)&mask
   native_b=((shifted&28)+advance)&mask
   lowered=d
   for _ in range(4):lowered=(lowered-c)&((1<<64)-1)
   assert lowered&mask==native_d
   assert ((((c&7)<<2)+advance)&mask)==native_b
   # The unchanged ADD -12 sees exactly the original EBP and sets the same flags.
   assert ((lowered-12)&mask)==((native_d-12)&mask)
   n+=1
out={'guard_checks':checks,'arithmetic_cases':n,'status':'passed'}
Path('/workspaces/kprog-raw/xtetlimit74/lowering-check.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out))
