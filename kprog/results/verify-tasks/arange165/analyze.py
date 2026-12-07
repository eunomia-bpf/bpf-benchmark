from pathlib import Path
from elftools.elf.elffile import ELFFile
import struct,json,bisect,hashlib
R=Path('/workspaces/kprog-raw/arange164/typed')
def analyze(b):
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
 return sections
records=[]
for line in (R/'requests.tsv').read_text().splitlines():
 row=line.split('\t');key=row[0]+'-'+row[2];d=R/'gen'/key;g=d/'gen.json';m=R/(key+'-memory.json');x=dict(request=key,memory=json.loads(m.read_text()) if m.exists() else None)
 if not g.exists():x['status']='running'
 else:
  v=json.loads(g.read_text());x.update(status=v['status'],source_commit=v.get('source_commit_end',v.get('source_commit')))
  if v['status']=='generated':
   b=d/'trusted_arm64.bpf.o';x.update(B=str(b),B_sha256=hashlib.sha256(b.read_bytes()).hexdigest(),sections=analyze(b))
  else:
   lp=d/'generation.log';s=lp.read_text() if lp.exists() else str(v.get('error_head',v.get('error','')));x.update(stage='Live Interval Analysis' if 'Live Interval' in s else 'generation',message='LLVM ERROR: out of memory' if 'out of memory' in s else str(v.get('error',''))[-300:])
 records.append(x)
(R/'instruction-evidence.json').write_text(json.dumps(records,indent=2)+'\n')
for x in records:print(x['request'].rsplit('-',1)[1],x['status'],[(s['frame'],s['instructions'],s['first_frame_over_512']['B'] if s['first_frame_over_512'] else None) for s in x.get('sections',[])], 'peak_rss_kib',x['memory']['peak_process_rss_kib'] if x['memory'] else None)
