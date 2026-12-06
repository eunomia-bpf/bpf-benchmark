from pathlib import Path
from collections import Counter
import struct,json,re,bisect,hashlib
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/atetframe156');G=Path('/workspaces/kprog-raw/atetframe156/gen');frames=json.loads((R/'candidate-frame-measurements.json').read_text());out={}
for key,sections in frames.items():
 obj=G/key/'trusted_arm64.bpf.o';item=dict(sections=sections,B_sha256=hashlib.sha256(obj.read_bytes()).hexdigest())
 mir=Path('/var/tmp/kprog-tmp/atetframe156/captured-paired')/key/'3-trusted_arm64.bpf.ordered.mir'
 head=mir.read_text().split('body:             |',1)[0];cells=[]
 for m in re.finditer(r'^  - \{ id: (\d+),.*?\}\n',head,re.M|re.S):
  kind=re.search(r'type: ([\w-]+)',m[0]);size=re.search(r'size: (\d+)',m[0])
  if kind and size:cells.append(dict(slot=int(m[1]),kind=kind[1],bytes=int(size[1])))
 item['cells']=cells;item['cell_counts']=dict(Counter(x['kind'] for x in cells));item['cell_bytes']={k:sum(x['bytes'] for x in cells if x['kind']==k) for k in item['cell_counts']}
 with obj.open('rb') as f:
  e=ELFFile(f);b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
  def st(i):return strings[i:strings.index(b'\0',i)].decode(errors='replace')
  x=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIIIII',x);p=h[3]+h[6];end=p+h[7];size=struct.unpack_from('<I',x,p)[0];p+=4
  while p<end:
   name,num=struct.unpack_from('<II',x,p);p+=8;records=[]
   for _ in range(num):
    off,file,line,col=struct.unpack_from('<IIII',x,p);p+=size;records.append(dict(B=off//8,file=st(file),text=st(line),line=col>>10,col=col&1023))
   first=sections.get(st(name),{}).get('first_beyond_512')
   if first:
    n=first['B'];idx=bisect.bisect_right([v['B'] for v in records],n)-1
    item['first_deep_source']=dict(first,source=records[idx])
 out[key]=item
(R/'candidate-frame-evidence.json').write_text(json.dumps(out,indent=2)+'\n')
for k,v in out.items():print(k,v['cell_counts'],v['cell_bytes'],v.get('first_deep_source',{}).get('source',{}).get('text',''))
