import json,re,struct,subprocess
from pathlib import Path
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/xlimit36')
key=R.joinpath('requests.tsv').read_text().split('\t')[0]+'-post-g3rXmG'
obj=R/'gen'/key/'trusted_x86.bpf.o'
frames=[]
with obj.open('rb') as f:
 e=ELFFile(f)
 for sym in e.get_section_by_name('.symtab').iter_symbols():
  if sym['st_info']['type']!='STT_FUNC' or not sym['st_size']:continue
  sec=e.get_section(sym['st_shndx']);data=sec.data()[sym['st_value']:sym['st_value']+sym['st_size']];depth=0;calls=0
  for i in range(0,len(data),8):
   code,regs,off,imm=struct.unpack_from('<BBhi',data,i)
   dst,src=regs&15,regs>>4
   if (code&7 in (1,2,3) and (dst==10 or src==10) and off<0):depth=max(depth,-off)
   if code==0xbf and src==10 and i+16<=len(data):
    c,r,o,v=struct.unpack_from('<BBhi',data,i+8)
    if c==7 and r&15==dst and v<0:depth=max(depth,-v)
   if code==0x85 and src==1:calls+=1
  frames.append(dict(name=sym.name,section=sec.name,frame=depth,rounded=(depth+31)//32*32,calls=calls))
result=dict(frames=frames,rounded_chain=sum(x['rounded'] for x in frames))
(R/'frame-evidence.json').write_text(json.dumps(result,indent=2))
print(json.dumps(result))
assert result['rounded_chain'] <= 512, 'stack frame chain exceeds 512 B'
