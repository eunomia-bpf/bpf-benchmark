from pathlib import Path
from elftools.elf.elffile import ELFFile
import json,struct,subprocess
R=Path('/workspaces/kprog-raw/xframe56');summary=[]
for obj in [R/'isolated.bpf.o']:
 post='post-MtIuQx-isolated';functions=[]
 meta=obj.parent/'gen.json'
 if meta.exists():
  identity=json.loads(meta.read_text());identity['verify_commit']='c65d03ba6587a59916d4e33853e8757c12664b10';meta.write_text(json.dumps(identity,indent=2))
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
    start=s['st_value']//8;end=(s['st_value']+s['st_size'])//8 if s['st_size'] else (symbols[j+1]['st_value']//8 if j+1<len(symbols) else len(data)//8);frame=0;calls=[]
    for pc in range(start,end):
     op,regs,off,imm=struct.unpack_from('<BBhi',data,pc*8);src=regs>>4;dst=regs&15
     if op==0x85 and src==1:
      target=external.get((index,pc))
      if target is None:calls.append((index,pc+1+imm))
      elif target['st_shndx']!='SHN_UNDEF':calls.append((target['st_shndx'],target['st_value']//8+imm+1))
     if op&7 in (1,2,3) and op&0xe0==0x60 and (src if op&7==1 else dst)==10 and off<0:frame=max(frame,-off)
    functions.append(dict(section=sec.name,section_index=index,name=s.name,start=start,frame=frame,rounded=(frame+31)//32*32,calls=calls))
 by={(x['section_index'],x['start']):x for x in functions};chains=[]
 def chain(fn,path):
  assert fn['name'] not in path,'recursive call graph'
  path=path+[fn['name']]
  if not fn['calls']:return [(path,fn['rounded'])]
  result=[]
  for callee in fn['calls']:
   assert tuple(callee) in by,callee
   result.extend((p,fn['rounded']+n) for p,n in chain(by[tuple(callee)],path))
  return result
 for fn in functions:
  for path,n in chain(fn,[]):chains.append(dict(functions=path,rounded_combined_frame_bytes=n,fits_512=n<=512))
 old=Path('/workspaces/kprog-raw/xframe54/candidate-gen/x86_kvm_corpus_20261201_143829_608812-post-MtIuQx/trusted_x86.bpf.o')
 p=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py',str(old),str(obj)],stdin=subprocess.DEVNULL,capture_output=True,text=True)
 assert p.returncode in (0,1),(p.returncode,p.stderr)
 row=dict(request=post,object=str(obj),candidate_commit=(R/'candidate.commit').read_text().strip(),functions=functions,call_chains=chains,comparison=p.stdout.strip(),fits_512=all(c['fits_512'] for c in chains))
 (R/(post+'-frames.json')).write_text(json.dumps(row,indent=2));summary.append(row);print(post,'frames',[f['frame'] for f in functions],'chains',[c['rounded_combined_frame_bytes'] for c in chains],p.stdout.strip())
(R/'isolated-measurements.json').write_text(json.dumps(summary,indent=2))
