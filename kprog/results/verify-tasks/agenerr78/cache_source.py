import json,struct,bisect,re
from pathlib import Path
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/agenerr78')
rec=next(iter(json.loads(Path('/workspaces/kprog-raw/agenerr76/records.json').read_text()).values()))
source=Path('/var/tmp/kprog-tmp/agenerr78/post-xKDiTz.c').read_text().splitlines()
markers=[(i+1,s.strip()) for i,s in enumerate(source) if re.search(r'/\* 0x[0-9a-f]+:',s)];positions=[x[0] for x in markers]
with open(rec['B'],'rb') as f:
 e=ELFFile(f);b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def st(i):return strings[i:strings.index(b'\0',i)].decode(errors='replace')
 x=e.get_section_by_name('.BTF.ext').data();head=struct.unpack_from('<HBBIIIIIII',x);p=head[3]+head[6];end=p+head[7];size=struct.unpack_from('<I',x,p)[0];p+=4;sections={}
 while p<end:
  name,num=struct.unpack_from('<II',x,p);p+=8;records=[];caller=None
  for _ in range(num):
   off,file,line,col=struct.unpack_from('<IIII',x,p);p+=size;r={'B':off//8,'file':st(file),'text':st(line),'line':col>>10,'col':col&1023}
   if r['file'].endswith('trusted_arm64.bpf.c') and 0<r['line']<=len(source):
    r['source_line_matches']=source[r['line']-1].strip()==r['text'].strip();q=bisect.bisect_right(positions,r['line'])-1
    r['P']=markers[q][1] if q>=0 else None;caller=dict(r)
   elif caller:r['P_expansion']=caller.get('P');r['expansion_source']=caller
   records.append(r)
  sections[st(name)]=records
 main=next(s for s in sections if s!='.text');out={'source_commit':rec['source_commit'],'main_section':main,'main_length':e.get_section_by_name(main).data_size//8,'sections':sections}
(R/'source-index.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
print('source index rows',sum(len(x) for x in sections.values()),'bytes',(R/'source-index.json').stat().st_size)
