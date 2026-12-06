from pathlib import Path
from elftools.elf.elffile import ELFFile
import struct,bisect,json,re,collections
R=Path('/workspaces/kprog-raw/aframe182');C=Path('/var/tmp/kprog-tmp/aframe182/reconstructed.bpf.c').read_text().splitlines();G=next(Path('/workspaces/kprog-raw/aframe165/gen').glob('*post-HZ4h1r'));B=G/'trusted_arm64.bpf.o'
with B.open('rb') as f:
 e=ELFFile(f);b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);ss=b[h[3]+h[6]:h[3]+h[6]+h[7]];st=lambda i:ss[i:ss.index(b'\0',i)].decode(errors='replace');x=e.get_section_by_name('.BTF.ext').data();hh=struct.unpack_from('<HBBIIIIIII',x);o=hh[3]+hh[6];end=o+hh[7];sz=struct.unpack_from('<I',x,o)[0];o+=4;secs={}
 while o<end:
  name,num=struct.unpack_from('<II',x,o);o+=8;rows=[]
  for _ in range(num):
   off,fi,li,col=struct.unpack_from('<IIII',x,o);o+=sz;rows.append(dict(B=off//8,file=st(fi),text=st(li),line=col>>10))
  secs[st(name)]=rows
 sec='kprobe/trusted';data=e.get_section_by_name(sec).data();lines=secs[sec];offs=[r['B'] for r in lines];ins=[struct.unpack_from('<BBhi',data,n) for n in range(0,len(data),8)]
 def mapping(n):
  at=bisect.bisect_right(offs,n)-1;r=dict(lines[at]);r['line_matches']=r['line']<=len(C) and C[r['line']-1].strip()==r['text'].strip()
  if r['line_matches']:
   for v in reversed(C[max(0,r['line']-201):r['line']]):
    m=re.search(r'/\* 0x([0-9a-f]+): (.*?) \*/',v)
    if m:r.update(P='0x'+m[1],native=m[2]);break
  return r
 fields={}
 for field in [-160,-168]:
  stores=[]
  for n,(op,r,off,imm) in enumerate(ins):
   if op==0x7b and r&15==10 and off==field:
    m=mapping(n);m['store_B']=n;m['window']=[dict(B=k,op=hex(ins[k][0]),dst=ins[k][1]&15,src=ins[k][1]>>4,off=ins[k][2],imm=ins[k][3]) for k in range(max(0,n-5),n+1)];stores.append(m)
  fields[str(field)]=stores
 (R/'packed-field-stores.json').write_text(json.dumps(fields,indent=2)+'\n')
 for field,stores in fields.items():
  print('field',field,'stores',len(stores),'mapped',sum('P' in x for x in stores));print([(x['store_B'],x.get('P'),x.get('native')) for x in stores[:5]])
 (R/'entry-line-map.json').write_text(json.dumps([dict(instruction=n,**mapping(n)) for n in range(7523,7561)],indent=2)+'\n')
