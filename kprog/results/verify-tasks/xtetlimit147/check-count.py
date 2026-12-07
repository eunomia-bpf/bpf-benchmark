import importlib.util,json,random,sys
from pathlib import Path
from types import SimpleNamespace
ROOT=Path('/var/tmp/kprog-worktrees/kprog-xtetlimit147')
sys.path.insert(0,str(ROOT/'kprog/x86/micro-prog'))
import generate_micro_sim_proofs as isa
from x86_boolean_reduction import remaining_count_subtractions
from x86_abi import TAG_SCALAR
native=json.loads(Path('/workspaces/kprog-raw/xtetlimit145/native-decoded.json').read_text())['native']
insns=[isa.NativeInsn(addr=int(i['P'],16),raw=i['raw'],mnemonic=i['mnemonic'],operands=tuple(i['operands']),reloc_symbol=i['reloc_symbol'],reloc_target=i['reloc_target']) for i in native]
regs=(*dict.fromkeys(r[0] for r in isa.REGS.values()),'X86_XMM0')
state=SimpleNamespace(tags=(TAG_SCALAR,)*len(regs))
states={(0,i.addr):state for i in insns}
matched=remaining_count_subtractions(insns,states,isa=isa)
assert set(matched)=={0x9cf,0x2b3c},matched
negative=0
for pc in matched:
 # An extra entry after the zero seed would break the closed diamond.
 extra=isa.NativeInsn(addr=0x90000,raw='',mnemonic='jmp',operands=(f'{pc:x}',))
 assert pc not in remaining_count_subtractions(insns+[extra],states,isa=isa)
 negative+=1
 extra=isa.NativeInsn(addr=0x90001,raw='',mnemonic='lea',operands=('rax','[rip]'),reloc_symbol='entry',reloc_target=pc)
 assert pc not in remaining_count_subtractions(insns+[extra],states,isa=isa)
 negative+=1
 bad=dict(states);tags=list(state.tags);tags[regs.index(matched[pc][0])]|=64
 bad[(1,pc)]=SimpleNamespace(tags=tuple(tags))
 assert pc not in remaining_count_subtractions(insns,bad,isa=isa)
 negative+=1
for pc in (0x9b8,0x2b29):
 changed=[isa.NativeInsn(**dict(i.__dict__,mnemonic='cmova')) if i.addr==pc else i for i in insns]
 assert len(remaining_count_subtractions(changed,states,isa=isa))==1
 negative+=1
count=0
rng=random.Random(147)
for width in (8,32):
 mask=(1<<width)-1
 pairs=((n,r) for n in range(256) for r in range(256)) if width==8 else ((rng.getrandbits(32),rng.getrandbits(32)) for _ in range(200000))
 for n,r in pairs:
  amount=(min(n,r)+int(n<r))&mask
  original=(r-amount)&mask
  lowered=r-n-1 if n<r else 0
  assert original==lowered and 0<=lowered<=r
  count+=1
for n in (0,1,4095,4096,4097,0x7fffffff,0x80000000,0xfffffffe,0xffffffff):
 for r in range(4097):
  assert ((r-(min(n,r)+(n<r)))&0xffffffff)==(r-n-1 if n<r else 0)
  count+=1
result=dict(matched_P=[hex(p) for p in matched],negative_recognition_checks=negative,arithmetic_checks=count,identity_domain='all uint32 n,r; proof by n<r / n>=r, not a sampled bound assumption',flags='unchanged SUB32 operands and equal result feed the original flag macro')
Path('/workspaces/kprog-raw/xtetlimit147/count-checks.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
