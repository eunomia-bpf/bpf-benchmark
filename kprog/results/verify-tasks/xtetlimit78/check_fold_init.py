import json,random,struct
from pathlib import Path
from elftools.elf.elffile import ELFFile
with open('/var/tmp/kprog-tmp-fold-init78.o','rb') as f:
 code=ELFFile(f).get_section_by_name('.text').data()
insns=list(struct.iter_unpack('<BBhi',code)); mask=(1<<64)-1
rng=random.Random(77)
values=list(range(1<<16))+[0x7fffffff,0x80000000,0xfffffffe,0xffffffff]+[rng.getrandbits(32) for _ in range(100000)]
for v in values:
 r=[0]*11;r[1]=v | (rng.getrandbits(32)<<32)
 for op,ds,off,imm in insns:
  d,s=ds&15,ds>>4
  if op==0x95:break
  if op==0xbf:r[d]=r[s]
  elif op==0x67:r[d]=(r[d]<<imm)&mask
  elif op==0x77:r[d]>>=imm
  elif op==0x17:r[d]=(r[d]-imm)&mask
  elif op==0x57:r[d]&=imm&mask
  elif op==0xb4:r[d]=imm&0xffffffff
  elif op==0xbc:r[d]=r[s]&0xffffffff
  elif op==0xa4:r[d]=(r[d]^imm)&0xffffffff
  elif op==0x64:r[d]=(r[d]<<imm)&0xffffffff
  elif op==0xa7:r[d]^=imm&mask
  else:raise ValueError(hex(op))
 assert r[0]==2*int(v==6),(v,r[0])
out={'status':'passed','cases':len(values),'compiled_instructions':len(insns),'checks':['all 16-bit inputs','32-bit signed and unsigned boundaries','100000 deterministic 32-bit inputs','arbitrary upper ABI register bits']}
Path('/workspaces/kprog-raw/xtetlimit78/fold-init-check.json').write_text(json.dumps(out,indent=2)+'\n')
print(out)
