from pathlib import Path
from elftools.elf.elffile import ELFFile
import json,struct,collections
R=Path('/workspaces/kprog-raw/sregen1')
def frames(path):
 out=[]
 with open(path,'rb') as f:
  e=ELFFile(f);sym=e.get_section_by_name('.symtab')
  for s in sym.iter_symbols():
   if s['st_info']['type']!='STT_FUNC' or not s['st_size']:continue
   sec=e.get_section(s['st_shndx']);data=sec.data()[s['st_value']:s['st_value']+s['st_size']]
   depth=0;stack={}
   for i in range(0,len(data),8):
    op,reg,off,imm=struct.unpack_from('<BBhi',data,i);dst=reg&15;src=reg>>4;cls=op&7
    if cls in (1,2,3):
     base=src if cls==1 else dst
     if base==10:depth=max(depth,-off)
     elif base in stack:depth=max(depth,-(stack[base]+off))
     if cls==1:stack.pop(dst,None)
    elif op==0xbf:
     if src==10:stack[dst]=0
     elif src in stack:stack[dst]=stack[src]
     else:stack.pop(dst,None)
    elif op in (0x07,0x17) and dst in stack:
     stack[dst]+=imm if op==0x07 else -imm;depth=max(depth,-stack[dst])
    elif cls in (4,7):stack.pop(dst,None)
    elif op==0x85:
     for reg in range(6):stack.pop(reg,None)
   out.append(dict(function=s.name,section=sec.name,depth=depth,rounded=(depth+31)//32*32))
 return dict(functions=out,rounded_chain_upper_bound=sum(x['rounded'] for x in out))
if __name__=='__main__':
 rec=json.loads((R/'records.json').read_text())
 for x in rec.values():
  if x['status']=='changed-B-needs-frame-check-and-first-load':
   x['frames']=frames(x['B'])
   x['status']='changed-B-ready-for-first-load' if x['frames']['rounded_chain_upper_bound']<=512 else 'changed-B-chain-over-512'
 (R/'records.json').write_text(json.dumps(rec,indent=2)+'\n')
 print(dict(collections.Counter((x['arch'],x['status']) for x in rec.values())))
 for x in rec.values():
  if 'frames' in x:print(x['arch'],x['request'],x['frames']['rounded_chain_upper_bound'],[(f['depth'],f['rounded']) for f in x['frames']['functions']])
