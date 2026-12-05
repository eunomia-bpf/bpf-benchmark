import json,struct,sys,bisect,re
from pathlib import Path
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/agenerr68')
rec=next(x for x in json.loads(Path('/workspaces/kprog-raw/agenerr66/records.json').read_text()).values() if x['post']=='post-xKDiTz')
with open(rec['B'],'rb') as f:
 e=ELFFile(f); b=e.get_section_by_name('.BTF').data(); h=struct.unpack_from('<HBBIIIII',b); strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def st(i):return strings[i:strings.index(b'\0',i)].decode(errors='replace')
 x=e.get_section_by_name('.BTF.ext').data();head=struct.unpack_from('<HBBIIIIIII',x); p=head[3]+head[6];end=p+head[7];size=struct.unpack_from('<I',x,p)[0];p+=4;sections={}
 while p<end:
  name,num=struct.unpack_from('<II',x,p);p+=8;records=[]
  for _ in range(num):
   off,file,line,col=struct.unpack_from('<IIII',x,p);p+=size;records.append({'B':off//8,'file':st(file),'text':st(line),'line':col>>10,'col':col&1023})
  sections[st(name)]=records
 main=next(s for s in sections if s!='.text');base=e.get_section_by_name(main).data_size//8
 import gzip
 source=gzip.decompress((R/'retained-candidate.c.gz').read_bytes()).decode().splitlines();out=[]
 for n in map(int,sys.argv[1:]):
  sec='.text' if n>=base else main;idx=n-base if n>=base else n;rows=sections[sec];q=bisect.bisect_right([v['B'] for v in rows],idx)-1;r=dict(rows[q]);r.update(B=n,section=sec)
  if r['file'].endswith('.c'):
   at=min(r['line'],len(source));r['native_region']=next((v.strip() for v in reversed(source[max(0,at-150):at]) if re.match(r'arm64_l_[0-9a-f]+:',v)),None);r['BTF_text_matches_retained_C']=source[at-1].strip()==r['text'].strip();r['P']=next((v.strip() for v in reversed(source[max(0,at-150):at]) if re.search(r'/\* 0x[0-9a-f]+:',v)),None)
  out.append(r)
 (R/'source-map.json').write_text(json.dumps(out,indent=2)+'\n');print('mapped', len(out), 'instruction indices')
