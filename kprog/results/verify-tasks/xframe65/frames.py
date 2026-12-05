from pathlib import Path
from elftools.elf.elffile import ELFFile
import struct
def frames(obj):
 functions=[]
 with obj.open('rb') as f:
  elf=ELFFile(f);tab=elf.get_section_by_name('.symtab');external={}
  for sec in elf.iter_sections():
   if sec['sh_type'] in ('SHT_REL','SHT_RELA'):
    syms=elf.get_section(sec['sh_link'])
    for rel in sec.iter_relocations():
     if rel['r_info_type']==10:external[(sec['sh_info'],rel['r_offset']//8)]=syms.get_symbol(rel['r_info_sym'])
  for index,sec in enumerate(elf.iter_sections()):
   if not sec['sh_flags']&4 or not sec['sh_size']:continue
   data=sec.data();symbols=sorted((s for s in tab.iter_symbols() if s['st_shndx']==index and s['st_info']['type']=='STT_FUNC'),key=lambda s:s['st_value'])
   assert symbols,sec.name
   for j,s in enumerate(symbols):
    start=s['st_value']//8
    end=(s['st_value']+s['st_size'])//8 if s['st_size'] else (symbols[j+1]['st_value']//8 if j+1<len(symbols) else len(data)//8)
    frame=0;calls=[]
    for pc in range(start,end):
     op,regs,off,imm=struct.unpack_from('<BBhi',data,pc*8);src=regs>>4;dst=regs&15
     if op==0x85 and src==1:
      target=external.get((index,pc))
      if target is None:calls.append((index,pc+1+imm))
      elif target['st_shndx']!='SHN_UNDEF':calls.append((target['st_shndx'],target['st_value']//8+imm+1))
     if op&7 in (1,2,3) and op&0xe0==0x60 and (src if op&7==1 else dst)==10 and off<0:frame=max(frame,-off)
    functions.append(dict(section=sec.name,section_index=index,name=s.name,start=start,frame=frame,rounded=(max(frame,1)+31)//32*32,calls=calls))
 by={(x['section_index'],x['start']):x for x in functions}
 def chain(fn,path):
  key=(fn['section_index'],fn['start']);assert key not in path,'recursive call graph'
  path=path+[key]
  if not fn['calls']:return [(path,fn['rounded'])]
  result=[]
  for callee in fn['calls']:
   assert tuple(callee) in by,callee
   result.extend((p,fn['rounded']+n) for p,n in chain(by[tuple(callee)],path))
  return result
 chains=[dict(functions=[by[k]['name'] for k in p],rounded_combined_frame_bytes=n) for fn in functions for p,n in chain(fn,[])]
 return functions,chains,max((x['rounded_combined_frame_bytes'] for x in chains),default=0)
