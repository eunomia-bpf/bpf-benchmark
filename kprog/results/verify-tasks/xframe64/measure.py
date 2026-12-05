from pathlib import Path
from elftools.elf.elffile import ELFFile
import json,struct,subprocess,hashlib,collections
R=Path('/workspaces/kprog-raw/xframe63')
cohort=json.loads((R/'cohort.json').read_text())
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
dest=Path('/workspaces/kprog-raw/xframe64/measurements.json')
prior=dest if dest.exists() else R/'measurements.json'
previous={x['request_context']:x for x in json.loads(prior.read_text())}
out=[]
for row in cohort:
 if previous.get(row['request_context'],{}).get('status') not in (None,'generation-pending'):
  out.append(previous[row['request_context']]);continue
 key=row['request_context'];g=None
 for root in [R/'gen',Path('/workspaces/kprog-raw/xframe62/gen'),Path('/workspaces/kprog-raw/xframe61/gen')]:
  if (root/key/'gen.json').exists():g=root/key;break
 r=dict(application=row['application'],request=row['request'],request_context=key,source_commit='9f1f7cd83b5b389ed13cc0cf5376f790c603c00f',
        baseline_B=row['B_object'],baseline_B_identity=row['index_key'],baseline_status=row['status'],
        baseline_first_refusal_class=row['first_refusal_class'],baseline_first_refusal=row['first_refusal'],
        baseline_B_index=row['B_index'],baseline_processed=row['processed'],baseline_log=row['verifier_log'],status='generation-pending')
 if g:
  meta=json.loads((g/'gen.json').read_text());r['generation']=meta;r['gen_dir']=str(g)
  if meta['status']!='generated':r.update(status='generation-error',generation_error=meta.get('error',''))
  else:
   obj=g/'trusted_x86.bpf.o'
   p=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py',row['B_object'],str(obj)],stdin=subprocess.DEVNULL,capture_output=True,text=True)
   assert p.returncode in (0,1),(p.returncode,p.stderr)
   funcs,chains,n=frames(obj)
   same=p.stdout.startswith('same ')
   r.update(new_B=str(obj),new_B_sha256=hashlib.sha256(obj.read_bytes()).hexdigest(),functions=funcs,call_chains=chains,
      frame_chain_bytes=n,fits_512=n<=512,comparison='same' if same else 'different',comparison_output=p.stdout.strip(),
      status='retained-same' if same else 'eligible' if n<=512 else 'frame-chain-over-512')
 out.append(r)
dest.write_text(json.dumps(out,indent=2))
print('states',dict(collections.Counter(x['status'] for x in out)))

