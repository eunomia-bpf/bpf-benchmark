from pathlib import Path
from elftools.elf.elffile import ELFFile
import struct,json,hashlib,subprocess,sys,tarfile
R=Path('/workspaces/kprog-raw/acensus2');D=Path(sys.argv[1]);I=json.loads((R/'acensus4-census-load-index.json').read_text());out=[]
for post in ['post-Zt2wdi','post-j2sAMn']:
 key=next(k for k in I if k.endswith(post));rec=I[key];p=R/'gen'/key/'trusted_arm64.bpf.o'
 with p.open('rb') as f:
  e=ELFFile(f); sym=e.get_section_by_name('.symtab'); sections=[]; references=[]
  for n,s in enumerate(e.iter_sections()):
   if s['sh_flags']&4:
    calls=[];addr=[]
    for j in range(0,s.data_size,8):
     op,reg,ofs,imm=struct.unpack_from('<BBhi',s.data(),j)
     if op==0x85 and reg>>4==1:calls.append({'index':j//8,'target':j//8+imm+1})
     if op==0x18 and reg>>4==4:addr.append({'index':j//8,'target':j//8+imm+1})
    funcs=[{'name':z.name,'offset':z['st_value'],'bytes':z['st_size']} for z in sym.iter_symbols() if z['st_info']['type']=='STT_FUNC' and z['st_shndx']==n]
    sections.append({'index':n,'name':s.name,'instructions':s.data_size//8,'functions':funcs,'calls':calls,'function_addresses':addr})
  for s in e.iter_sections():
   if s['sh_type'] not in {'SHT_REL','SHT_RELA'}:continue
   t=e.get_section(s['sh_info']); sy=e.get_section(s['sh_link'])
   for rel in s.iter_relocations():
    z=sy.get_symbol(rel['r_info_sym'])
    if z.name=='arm64_sim_bpf_copy_scalar8' or z['st_shndx']==e.get_section_index('.text'):
     references.append({'section':t.name,'allocated':bool(t['sh_flags']&2),'symbol':z.name,'offset':rel['r_offset']})
  b=e.get_section_by_name('.BTF').data();so,sl=struct.unpack_from('<II',b,16);h=struct.unpack_from('<I',b,4)[0];strings=b[h+so:h+so+sl]
  ext=e.get_section_by_name('.BTF.ext').data();h,fo,fl=struct.unpack_from('<III',ext,4);off=h+fo;end=off+fl;size=struct.unpack_from('<I',ext,off)[0];off+=4;info=[]
  while off<end:
   no,n=struct.unpack_from('<II',ext,off);off+=8;records=[]
   for _ in range(n):
    pos,tid=struct.unpack_from('<II',ext,off);off+=size;records.append({'offset':pos,'type_id':tid})
   info.append({'section':strings[no:].split(b'\0',1)[0].decode(),'records':records})
  row={'post':post,'key':key,'artifact':str(p),'B_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'generation':rec['generation'],'verify_commit':rec['verify_commit'],'load_phase':rec['phase'],'sections':sections,'func_info':info,'extra_function_references':references}
  out.append(row);print(post,'functions',sum(len(s['functions']) for s in sections),'func_info',sum(len(s['records']) for s in info),'calls',sum(len(s['calls']) for s in sections),'function addresses',sum(len(s['function_addresses']) for s in sections),'allocated extra references',sum(x['allocated'] for x in references),'sections',[(s['name'],s['instructions']) for s in sections])
(D/'metadata-loss-diagnosis.json').write_text(json.dumps(out,indent=2)+'\n')
with tarfile.open(D/'metadata-loss-artifacts.tar.gz','w:gz') as t:
 for row in out:
  for n in ['trusted_arm64.bpf.o','trusted_arm64.proof.o','gen.json','cache.json','artifacts.json']:
   p=R/'gen'/row['key']/n;t.add(p,arcname=str(p.relative_to(R)),recursive=False)
  p=Path(I[row['key']]['records_dir'])/'load.log.gz';t.add(p,arcname=str(p.relative_to(R)),recursive=False)
