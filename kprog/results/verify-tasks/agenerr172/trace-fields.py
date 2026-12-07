from pathlib import Path
import sys,struct,json,collections
sys.path.insert(0,str(Path(__file__).parent));import mapping as m
from elftools.elf.elffile import ELFFile
with m.P.open('rb') as f:data=ELFFile(f).get_section_by_name('kprobe/trusted').data()
ops=[struct.unpack_from('<BBhi',data,i) for i in range(0,len(data),8)]
fields=[-8,-192,-264,-304,-320,-328,-336,-344];heads=[50682,52654,54626]
out={'B':str(m.P),'heads':[]}
for head in heads:
 ent={'head':head,'location':m.location(head),'fields':{}}
 for field in fields:
  stores=[];loads=[]
  for i,(op,rs,off,imm) in enumerate(ops):
   cls=op&7;dst=rs&15;src=rs>>4;size={0:4,8:2,16:1,24:8}.get(op&24,8)
   if cls not in (1,2,3) or not (off<field+8 and off+size>field):continue
   if cls==1 and src==10:kind=loads
   elif cls in (2,3) and dst==10:kind=stores
   else:continue
   kind.append({'B':i,'op':op,'dst':dst,'src':src,'offset':off,'imm':imm,'location':m.location(i)})
  ent['fields'][str(field)]={'near_stores':[x for x in stores if head-300<=x['B']<=head+400], 'near_loads':[x for x in loads if head-300<=x['B']<=head+400], 'last_preceding_store':next((x for x in reversed(stores) if x['B']<head),None),'next_load':next((x for x in loads if x['B']>head),None)}
 out['heads'].append(ent)
Path('/workspaces/kprog-raw/agenerr172/field-bytecode-evidence.json').write_text(json.dumps(out,indent=2)+'\n')
for ent in out['heads'][1:2]:
 for field,entry in ent['fields'].items():
  print(field)
  for k in ['last_preceding_store','next_load']:
   x=entry[k];print(k,x['B'],x['location'].get('P'),x['location']['line'],x['location']['text'].strip()[:130])
