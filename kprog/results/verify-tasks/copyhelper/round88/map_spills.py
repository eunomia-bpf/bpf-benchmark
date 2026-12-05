from pathlib import Path
from elftools.elf.elffile import ELFFile
from collections import defaultdict
import bisect,json,re,struct
raw=Path('/workspaces/kprog-raw/copyhelper88')
sources=list(Path('/var/tmp/kprog-tmp/copyhelper87/generation').glob('*post-fg2gAp/generated/trusted_x86.bpf.c'))
source=sources[0].read_text().splitlines();positions=defaultdict(list);native=[];pc=None
for n,line in enumerate(source):
 positions[line].append(n)
 m=re.search(r'/\* (0x[0-9a-f]+):',line)
 if m:pc=m[1]
 native.append(pc)
output={}
for tag in ['81','84','87']:
 obj=Path('/workspaces/kprog-raw/copyhelper'+tag+'/gen-x86/x86_kvm_corpus_20261201_164031_677736-post-fg2gAp/trusted_x86.bpf.o')
 with obj.open('rb') as f:
  elf=ELFFile(f);btf=elf.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',btf);strings=btf[h[3]+h[6]:h[3]+h[6]+h[7]]
  def st(i):return strings[i:strings.index(b'\0',i)].decode(errors='replace')
  data=elf.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIIIII',data);at=h[3]+h[6];end=at+h[7];size=struct.unpack_from('<I',data,at)[0];at+=4;rows=[]
  while at<end:
   name,num=struct.unpack_from('<II',data,at);at+=8
   for _ in range(num):
    off,file,line,col=struct.unpack_from('<IIII',data,at);at+=size
    if st(name)=='kprobe/trusted':rows.append((off//8,st(line),col>>10))
  keys=[r[0] for r in rows];code=elf.get_section_by_name('kprobe/trusted').data();events=[];sites=defaultdict(list)
  for at in range(0,len(code),8):
   op,reg,offset,imm=struct.unpack_from('<BBhi',code,at)
   if not ((op&7 in (2,3) and reg&15==10 or op&7==1 and reg>>4==10) and offset<0):continue
   n=at//8;row=rows[max(0,bisect.bisect_right(keys,n)-1)];choices=positions.get(row[1],[]);i=min(choices,key=lambda i:abs(i+1-row[2])) if choices else None
   p=native[i] if i is not None else None
   event=dict(B=n,offset=offset,read=op&7==1,source_line=row[2],native=p,source_text=row[1])
   if -offset>=512:events.append(event)
   if p in ['0x1330','0x43a9','0x458b','0x4752']:sites[p].append(event)
  output[tag]=dict(object=str(obj),deep_spills=events,sites=dict(sites))
(raw/'spill-sites.json').write_text(json.dumps(output,indent=2)+'\n')
for tag,x in output.items():
 print(tag, 'deep_accesses',len(x['deep_spills']), 'sites',{k:[(v['B'],v['offset'],'read' if v['read'] else 'write') for v in values] for k,values in x['sites'].items()})
