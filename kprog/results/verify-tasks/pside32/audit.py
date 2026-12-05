from pathlib import Path
from elftools.elf.elffile import ELFFile
import struct,json,hashlib,re,datetime,subprocess
R=Path('/workspaces/kprog-raw/pside32'); S=Path('/workspaces/repository'); K=Path('/workspaces/.agent-state/kprog-ck')
from functools import lru_cache
@lru_cache(None)
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''): h.update(b)
 return h.hexdigest()
def h(b):return hashlib.sha256(b).hexdigest()
def types(blob):
 _,_,_,hlen,toff,tlen,soff,slen=struct.unpack_from('<HBBIIIII',blob);ss=blob[hlen+soff:hlen+soff+slen];pos=hlen+toff;out={}
 def string(i):return ss[i:ss.index(b'\0',i)].decode()
 while pos<hlen+toff+tlen:
  no,info,t=struct.unpack_from('<III',blob,pos);kind=(info>>24)&31;n=info&65535;pos+=12
  extra={1:4,2:0,3:12,4:12*n,5:12*n,6:8*n,7:0,8:0,9:0,10:0,11:0,12:0,13:8*n,14:4,15:12*n,16:0,17:4,18:0,19:12*n}[kind]
  d={'name':string(no),'kind':kind,'type':t}
  if kind==13:d['params']=[{'name':string(a),'type':b} for a,b in struct.iter_unpack('<II',blob[pos:pos+extra])]
  out[len(out)+1]=d;pos+=extra
 assert pos==hlen+toff+tlen
 return out

def inspect(path,image=None):
 with path.open('rb') as f:
  e=ELFFile(f);ss={s.name:s for s in e.iter_sections()};st=e.get_section_by_name('.symtab');coord=e;coordinate_path=path
  if st is None:
   coordinate_path=K/'build-x86/vmlinux';coordinate_file=coordinate_path.open('rb');coord=ELFFile(coordinate_file);st=coord.get_section_by_name('.symtab')
  syms=list(st.iter_symbols());base=min(s['sh_addr'] for s in ss.values() if s['sh_flags']&2 and s['sh_type']!='SHT_NOBITS')
  data=image.read_bytes() if image else None
  def section(n):
   s=ss[n];off=s['sh_addr']-base;return data[off:off+s['sh_size']] if data is not None else s.data()
  blob=section('.BTF');ts=types(blob)
  def typename(i,seen=()):
   if not i:return 'void'
   if i in seen:return '#'+str(i)
   x=ts[i];k=x['kind'];n=x['name']
   if k==2:return typename(x['type'],seen+(i,))+' *'
   if k in [8,9,10,11,18]:return (n+'=' if n else '')+typename(x['type'],seen+(i,))
   return n or 'kind'+str(k)
  sets=[]
  for sym in syms:
   if not sym.name.startswith('__BTF_ID__set8__'):continue
   sec=coord.get_section(sym['st_shndx']);raw=section(sec.name);off=sym['st_value']-sec['sh_addr'];count,flags=struct.unpack_from('<II',raw,off);assert count<10000
   funcs=[]
   for bid,fl in struct.iter_unpack('<II',raw[off+8:off+8+8*count]):
    x=ts[bid]
    if x['kind']!=12:
     funcs.append({'id':bid,'name':x['name'],'flags':fl,'kind':x['kind'],'args':[],'return':None});continue
    pr=ts[x['type']]
    funcs.append({'id':bid,'name':x['name'],'flags':fl,'args':[dict(a,type_name=typename(a['type'])) for a in pr.get('params',[])],'return':typename(pr['type'])})
   sets.append({'name':sym.name.removeprefix('__BTF_ID__set8__'),'count':count,'flags':flags,'functions':funcs,'image_offset':sym['st_value']-base})
  banners=re.findall(rb'Linux version [^\x00\n]+',data if data is not None else ss['.rodata'].data())
  return {'path':str(image or path),'sha256':sha(image or path),'symbol_coordinate_elf':str(coordinate_path),'symbol_coordinate_sha256':sha(coordinate_path),'coordinate_scope':'ELF address offsets; arm64 Image independently matches full BTF bytes and selected set header shapes; no claim that ELF text matches Image','base':hex(base),'banner':[b.decode(errors='replace') for b in banners],'sections':{n:{'offset':ss[n]['sh_addr']-base,'size':len(section(n)),'sha256':h(section(n))} for n in ['.text','.BTF','.BTF_ids']},'function_ids':{v['name']:i for i,v in ts.items() if v['kind']==12 and v['name'] in ['bpf_arena_alloc_pages','bpf_arena_free_pages','bpf_arena_reserve_pages','bpf_dynptr_from_skb','bpf_dynptr_from_skb_meta']},'set8':sets}

out={'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'artifacts':{},'comparisons':{},'build_inputs':{}}
for arch in ['arm64','x86']:
 b=K/('build-'+arch)
 for name in ['vmlinux','vmlinux.unstripped']:
  out['artifacts'][arch+'-'+name]=inspect(b/name)
 if arch=='arm64':out['artifacts']['arm64-Image']=inspect(b/'vmlinux',b/'arch/arm64/boot/Image')
 else:out['artifacts']['x86-boot']=inspect(Path('/var/tmp/kprog-tmp/pside32/x86-boot.elf'))
 a=out['artifacts'][arch+'-vmlinux'];g=out['artifacts']['arm64-Image' if arch=='arm64' else 'x86-boot']
 out['comparisons'][arch]={n:a['sections'][n]['sha256']==g['sections'][n]['sha256'] for n in a['sections']}
 for n in ['.vmlinux.cmd','.vmlinux.unstripped.cmd','arch/arm64/boot/.Image.cmd','include/generated/compile.h','include/generated/utsrelease.h']:
  p=b/n
  if p.exists():out['build_inputs'][str(p)]={'sha256':sha(p),'text':p.read_text()}
 for n in ['vmlinux','vmlinux.unstripped','.tmp_vmlinux1.btf.o','.tmp_vmlinux1.BTF_ids','arch/arm64/boot/Image','arch/arm64/boot/vmlinux.bin','arch/x86/boot/bzImage']:
  p=b/n
  if p.exists():out['build_inputs'][str(p)]={'sha256':sha(p),'size':p.stat().st_size,'mtime_utc':datetime.datetime.fromtimestamp(p.stat().st_mtime,datetime.timezone.utc).isoformat()}
prev=json.loads((S/'kprog/results/verify-tasks/pside31/evidence.json').read_text());out['retained_records']=prev['records']
for row in out['retained_records']:
 row['current_digest_matches']={key:sha(row[path])==row['hashes'][key] for path,key in [('P_object','P_sha256'),('object','B_sha256'),('context','context_sha256'),('log','log_sha256')]}
ret=Path('/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin');out['retained_btf']={'path':str(ret),'sha256':sha(ret),'matches_Image':sha(ret)==out['artifacts']['arm64-Image']['sections']['.BTF']['sha256']}
# Join the predecessor's source registrations against each boot artifact, not mixed ELF tables.
prior=json.loads(Path('/workspaces/kprog-raw/pside30/registered-surface.json').read_text());out['boot_candidate_surfaces']=[]
for arch,key in [('arm64','arm64-Image'),('x86','x86-boot')]:
 old=json.loads(Path('/workspaces/kprog-raw/pside30/'+arch+'-target-sets.json').read_text());now=out['artifacts'][key];known={s['name']:s for s in now['set8']};oldsets={s['name']:s for s in old['set8']}
 diffs=[]
 for n,s in known.items():
  a={(f['name'],f['flags']) for f in oldsets.get(n,{}).get('functions',[])};b={(f['name'],f['flags']) for f in s['functions']}
  if a!=b:diffs.append({'set':n,'old_only':sorted(a-b),'Image_only':sorted(b-a)})
 target={'arch':arch,'scope':'Built-in candidate supersets; source registration joins remain source evidence, not live admission','groups':{},'previous_elf_set_differences':diffs}
 oldtarget=next(t for t in prior['targets'] if t['arch']==arch)
 for label,v in oldtarget['groups'].items():
  fs={f['name']:f for n in v['sets'] if n in known for f in known[n]['functions']}
  target['groups'][label]={'sets':v['sets'],'unique_functions':len(fs),'skb_parameter_candidates':[f for f in fs.values() if any('sk_buff' in a['type_name'] for a in f['args'])],'functions':list(fs.values())}
 out['boot_candidate_surfaces'].append(target)
(R/'provenance.json').write_text(json.dumps(out,indent=2)+'\n')
print('section_matches',out['comparisons'])
for t in out['boot_candidate_surfaces']:print(t['arch'],'changed_sets',len(t['previous_elf_set_differences']),'groups',[(k,v['unique_functions'],len(v['skb_parameter_candidates'])) for k,v in t['groups'].items()])
print('retained_digests',all(all(r['current_digest_matches'].values()) for r in out['retained_records']))
