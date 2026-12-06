import sys,json,struct
from elftools.elf.elffile import ELFFile
frames=[]
with open(sys.argv[1],'rb') as f:
 e=ELFFile(f)
 for sym in e.get_section_by_name('.symtab').iter_symbols():
  if sym['st_info']['type']!='STT_FUNC' or not sym['st_size']:continue
  section=e.get_section(sym['st_shndx']);data=section.data()[sym['st_value']:sym['st_value']+sym['st_size']];depth=0
  for c,r,o,m in struct.iter_unpack('<BBhi',data):
   if (c&7==1 and r>>4==10) or (c&7 in (2,3) and r&15==10):depth=max(depth,-o)
  frames.append(dict(function=sym.name,frame_bytes=depth,rounded=(depth+31)//32*32,instructions=len(data)//8))
print(json.dumps(dict(frames=frames,rounded_chain=sum(x['rounded'] for x in frames)),indent=2))
