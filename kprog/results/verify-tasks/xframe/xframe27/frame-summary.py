from pathlib import Path
import struct,sys,subprocess,json
for name in sys.argv[1:]:
 p=Path(name)
 if not p.exists() and not Path(str(p)+'.zst').exists():continue
 b=p.read_bytes() if p.exists() else subprocess.check_output(['zstd','-dc',str(p)+'.zst']);shoff=struct.unpack_from('<Q',b,40)[0];size,n=struct.unpack_from('<HH',b,58)
 lowest=0;count=0
 for i in range(n):
  sh=struct.unpack_from('<IIQQQQIIQQ',b,shoff+i*size)
  if not sh[2]&4:continue
  for j in range(sh[4],sh[4]+sh[5],8):
   op,regs,off,imm=struct.unpack_from('<BBhi',b,j);count+=1
   if (op&7 in (2,3) and regs&15==10) or (op&7==1 and regs>>4==10):lowest=min(lowest,off)
 print(p.parent.name,'B_instructions',count,'deepest_R10_offset',lowest)
