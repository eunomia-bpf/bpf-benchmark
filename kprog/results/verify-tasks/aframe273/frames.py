"""Report stack references and rounded direct-call chains in generated B."""
import json,struct,sys
from pathlib import Path
from elftools.elf.elffile import ELFFile
from elftools.elf.relocation import RelocationSection
path=Path(sys.argv[1]);out=Path(sys.argv[2])
with path.open('rb') as f:
 e=ELFFile(f);syms=e.get_section_by_name('.symtab');funcs=[];rel={}
 for sym in syms.iter_symbols():
  if sym['st_info']['type']=='STT_FUNC' and isinstance(sym['st_shndx'],int):funcs.append(dict(name=sym.name,section=sym['st_shndx'],start=sym['st_value'],size=sym['st_size'],frame=0,calls=[]))
 for sec in e.iter_sections():
  if isinstance(sec,RelocationSection):
   table=e.get_section(sec['sh_link'])
   for r in sec.iter_relocations():rel[(sec['sh_info'],r['r_offset'])]=table.get_symbol(r['r_info_sym'])
 def target(section,offset):return next((v['name'] for v in funcs if v['section']==section and v['start']==offset),None)
 for fn in funcs:
  data=e.get_section(fn['section']).data();prev=None
  for at in range(fn['start'],fn['start']+fn['size'],8):
   op,regs,offset,imm=struct.unpack_from('<BBhi',data,at);dst,src=regs&15,regs>>4
   if (op&7)==1 and src==10 or ((op&7) in (2,3) and dst==10):fn['frame']=max(fn['frame'],-offset)
   if op==7 and imm<0 and prev==(191,dst,10):fn['frame']=max(fn['frame'],-imm)
   if op==133 and src==1:
    sym=rel.get((fn['section'],at))
    if sym is not None:
     call=target(sym['st_shndx'],sym['st_value']+(imm+1)*8)
    else:call=target(fn['section'],at+(imm+1)*8)
    if call:fn['calls'].append(call)
   prev=op,dst,src
  fn['rounded_frame']=((fn['frame']+31)//32)*32
 by={v['name']:v for v in funcs}
 def chain(name,seen):
  assert name not in seen, 'recursive direct call graph'
  return by[name]['rounded_frame']+max([chain(n,seen|{name}) for n in by[name]['calls']]+[0])
 for fn in funcs:fn['rounded_chain']=chain(fn['name'],set())
 result=dict(object=str(path),method='negative R10 memory references and immediate R10-derived frame addresses; direct calls; 32-byte rounding',functions=funcs,max_rounded_chain=max([v['rounded_chain'] for v in funcs]+[0]))
 out.write_text(json.dumps(result,indent=2));print(json.dumps(dict(functions=len(funcs),max_rounded_chain=result['max_rounded_chain'],all_at_most_512=result['max_rounded_chain']<=512)))
