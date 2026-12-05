import struct,json,sys
from pathlib import Path
from elftools.elf.elffile import ELFFile
def measure(path):
 with open(path,'rb') as f:
  elf=ELFFile(f);symbols=elf.get_section_by_name('.symtab');funcs={}
  for sym in symbols.iter_symbols():
   if sym['st_info']['type']=='STT_FUNC' and isinstance(sym['st_shndx'],int) and sym['st_size']:
    sec=elf.get_section(sym['st_shndx']);start=sym['st_value']//8;end=(sym['st_value']+sym['st_size'])//8
    ins=list(struct.iter_unpack('<BBhi',sec.data()))[start:end]
    offsets=[-o for c,r,o,m in ins if (c&7==1 and r>>4==10) or (c&7 in (2,3) and r&15==10)]
    depth=max(offsets+[0]);funcs[sym.name]=dict(section=sec.name,start=start,end=end,frame=depth,rounded=(depth+31)//32*32,calls=[],deepest=[start+i for i,(c,r,o,m) in enumerate(ins) if o==-depth and ((c&7==1 and r>>4==10) or (c&7 in (2,3) and r&15==10))][:3])
  for sec in elf.iter_sections():
   if sec['sh_type'] not in ('SHT_REL','SHT_RELA'):continue
   target=elf.get_section(sec['sh_info']).name
   for rel in sec.iter_relocations():
    if rel['r_info_type']!=10:continue
    sym=symbols.get_symbol(rel['r_info_sym']);at=rel['r_offset']//8
    for data in funcs.values():
     if data['section']==target and data['start']<=at<data['end'] and sym.name in funcs:data['calls'].append(sym.name)
  def chain(name,seen=()):
   if name in seen:raise ValueError('recursive call')
   d=funcs[name];return d['rounded']+max([chain(c,seen+(name,)) for c in d['calls']]+[0])
  return dict(B=str(path),functions=funcs,rounded_chain=max([chain(n) for n in funcs]+[0]))
if __name__=='__main__':
 for p in sys.argv[1:]:
  row=measure(p);print(json.dumps(row))
