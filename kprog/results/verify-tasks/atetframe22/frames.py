from pathlib import Path
from elftools.elf.elffile import ELFFile
import struct,json,sys
rows=[]
for p in sorted(Path(sys.argv[1]).glob('*/trusted_arm64.bpf.o')):
 with p.open('rb') as f:
  e=ELFFile(f);fs=[]
  for sec in e.iter_sections():
   if not sec['sh_flags']&4 or not sec.data():continue
   ins=list(struct.iter_unpack('<BBhi',sec.data()));offsets=[];calls=0
   for op,regs,off,imm in ins:
    cl=op&7;dst=regs&15;src=regs>>4
    if (cl==1 and src==10) or (cl in (2,3) and dst==10):offsets.append(off)
    if cl in (4,7) and dst==10:raise RuntimeError('unexpected frame modification')
    if op==0x85 and src==1:calls+=1
   depth=max([-x for x in offsets]+[0]);fs.append(dict(section=sec.name,frame_bytes=depth,rounded_frame_bytes=(depth+31)//32*32,pseudo_calls=calls,instructions=len(ins)))
  rows.append(dict(request=p.parent.name,B=str(p),functions=fs))
Path(sys.argv[2]).write_text(json.dumps(rows,indent=2)+chr(10))
for row in rows:print(row['request'].split('-post-')[-1],row['functions'])
