"""Map this retained object's BTF locations to its native operations."""
import bisect,hashlib,json,re,struct
from pathlib import Path
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/atetframe253')
rec=json.loads(Path('/workspaces/kprog-raw/atetframe250/load-results.json').read_text())[0]
source=Path('/var/tmp/kprog-tmp/atetframe253/post-JJoagQ.c').read_text().splitlines()
ops={};cur={}
for i,line in enumerate(source,1):
 m=re.search(r'/\* (0x[0-9a-f]+): (.*?) \*/',line)
 if m:cur={'P':m[1],'native':m[2]}
 ops[i]=cur
with open(rec['B'],'rb') as f:
 e=ELFFile(f);b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def st(i):return strings[i:strings.index(b'\0',i)].decode(errors='replace')
 x=e.get_section_by_name('.BTF.ext').data();head=struct.unpack_from('<HBBIIIIIII',x);p=head[3]+head[6];end=p+head[7];size=struct.unpack_from('<I',x,p)[0];p+=4;sections={}
 while p<end:
  name,num=struct.unpack_from('<II',x,p);p+=8;rows=[]
  for _ in range(num):
   off,file,line,col=struct.unpack_from('<IIII',x,p);p+=size
   row={'B':off//8,'file':st(file),'text':st(line),'line':col>>10}
   if row['file'].endswith('.c'):row.update(ops.get(row['line'],{}))
   rows.append(row)
  sections[st(name)]=rows
 main='kprobe/trusted';base=e.get_section_by_name(main).data_size//8
 total=base+(e.get_section_by_name('.text').data_size//8 if e.get_section_by_name('.text') else 0)
 mapping={'source_commit':rec['source_commit'],'B_sha256':hashlib.sha256(Path(rec['B']).read_bytes()).hexdigest(),'source_sha256':hashlib.sha256('\n'.join(source).encode()).hexdigest(),'sections':sections,'main':main,'base':base,'total_slots':total}
 (R/'source-map.json').write_text(json.dumps(mapping,indent=2)+'\n')
 row=sections[main][bisect.bisect_right([x['B'] for x in sections[main]],7878)-1]
 assert row['P']=='0x190c' and row['line']==18464,row
 print('mapped',total,'instruction slots; terminal B7878 matches P0x190c')
