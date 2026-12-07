from pathlib import Path
from elftools.elf.elffile import ELFFile
import struct,json,bisect,hashlib
R=Path('/workspaces/kprog-raw/arange161');P=Path('/workspaces/kprog-raw/arange160/final');key='arm64_qemu_corpus_19700101_000003_665543-post-fSeJSO';b=P/'gen'/key/'trusted_arm64.bpf.o'
with b.open('rb') as f:
 e=ELFFile(f);bt=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',bt);st=bt[h[3]+h[6]:h[3]+h[6]+h[7]]
 def string(n):return st[n:st.index(b'\0',n)].decode(errors='replace')
 ext=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIIIII',ext);p=h[3]+h[6];end=p+h[7];size=struct.unpack_from('<I',ext,p)[0];p+=4;lines={}
 while p<end:
  name,num=struct.unpack_from('<II',ext,p);p+=8;rows=[]
  for _ in range(num):
   off,fn,ln,col=struct.unpack_from('<IIII',ext,p);p+=size;rows.append(dict(B=off//8,file=string(fn),source=string(ln),line=col>>10))
  lines[string(name)]=rows
 sections=[]
 for sec in e.iter_sections():
  if not sec['sh_flags']&4:continue
  data=sec.data();access=[]
  for i in range(0,len(data),8):
   op,regs,off,imm=struct.unpack_from('<BBhi',data,i)
   if ((op&7==1 and regs>>4==10) or (op&7 in (2,3) and regs&15==10)) and off<0:
    access.append(dict(B=i//8,opcode=op,registers=regs,offset=off,immediate=imm))
  def location(a):
   if a is None:return None
   rows=lines.get(sec.name,[]);j=bisect.bisect_right([x['B'] for x in rows],a['B'])-1
   return dict(**a,source_mapping=rows[j] if j>=0 else None)
  sections.append(dict(section=sec.name,instructions=len(data)//8,frame=max([-x['offset'] for x in access] or [0]),first_frame_over_512=location(next((x for x in access if x['offset'] < -512),None)),deepest_frame_access=location(min(access,key=lambda x:x['offset']) if access else None)))
errors=[]
for suffix in ['3JT6pR','7d0EC6']:
 d=P/'gen'/('arm64_qemu_corpus_19700101_000003_665543-post-'+suffix);s=(d/'generation.log').read_text()
 errors.append(dict(request=d.name,source_commit='2fe955e751b71ddd62a19422681d032366822491',stage='Live Interval Analysis',function='trusted_arm64_arm64_sim_xdp',message='LLVM ERROR: out of memory' if 'LLVM ERROR: out of memory' in s else 'see generation.log',generation_virtual_memory_limit_kib=6291456,log=str(d/'generation.log')))
summary=dict(source_commit='2fe955e751b71ddd62a19422681d032366822491',B=str(b),B_sha256=hashlib.sha256(b.read_bytes()).hexdigest(),sections=sections,generation_errors=errors,retained_region_evidence=json.loads(Path('/workspaces/kprog-raw/arange160/region-evidence.json').read_text())['top_regions'][:3])
(R/'instruction-evidence.json').write_text(json.dumps(summary,indent=2)+'\n')
for s in sections:
 print(s['section'],'instructions',s['instructions'],'frame',s['frame'],'first over-512',s['first_frame_over_512'])
print('generation errors',[(x['request'].rsplit('-',1)[1],x['stage'],x['message']) for x in errors])
