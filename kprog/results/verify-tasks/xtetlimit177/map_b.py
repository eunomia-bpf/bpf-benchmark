from pathlib import Path
from elftools.elf.elffile import ELFFile
import struct,json,gzip,re
raw=Path('/workspaces/kprog-raw/xtetlimit177')
p=Path('/workspaces/kprog-raw/xtetlimit176/gen/x86_kvm_corpus_20261201_164031_677736-post-13aOPX/trusted_x86.bpf.o')
with p.open('rb') as f:
 e=ELFFile(f); bt=e.get_section_by_name('.BTF').data(); h=struct.unpack_from('<HBBIIIII',bt); strings=bt[h[3]+h[6]:h[3]+h[6]+h[7]]
 def st(n):return strings[n:strings.find(b'\0',n)].decode(errors='replace')
 ext=e.get_section_by_name('.BTF.ext').data();eh=struct.unpack_from('<HBBIIIIIII',ext);start=eh[3]+eh[6];end=start+eh[7];size=struct.unpack_from('<I',ext,start)[0];at=start+4;lines={}
 while at<end:
  name,n=struct.unpack_from('<II',ext,at);at+=8;rows=[]
  for _ in range(n):
   off,file,line,lc=struct.unpack_from('<IIII',ext,at);at+=size
   rows.append({'B':off//8,'file':st(file),'line':lc>>10,'source':st(line)})
  lines[st(name)]=rows
 sec=e.get_section_by_name('kprobe/trusted').data();ins=[dict(B=n,op=op,dst=ds&15,src=ds>>4,off=off,imm=imm) for n,(op,ds,off,imm) in enumerate(struct.iter_unpack('<BBhi',sec))]
 def window(n,r=6):
  out=[]
  for i in ins[max(0,n-r):n+r+1]:
   m=max((x for x in lines['kprobe/trusted'] if x['B']<=i['B']),key=lambda x:x['B'],default={})
   out.append(dict(i,mapping=m))
  return out



 import bisect
 render=Path('/var/tmp/kprog-tmp/xtetlimit176/render.c').read_text().splitlines()
 labels=[(n,int(m[1],16)) for n,l in enumerate(render,1) if (m:=re.fullmatch(r'x86_l_([0-9a-f]+):',l))]
 lns=[n for n,p in labels]
 mappings=lines['kprobe/trusted'];bs=[x['B'] for x in mappings]
 from collections import defaultdict
 occurrences=defaultdict(list)
 for n,l in enumerate(render,1):occurrences[l].append(n)
 anchors=sorted({(x['line'],occurrences[x['source']][0]) for x in mappings if x['file'].endswith('.bpf.c') and len(occurrences[x['source']])==1})
 ans=[x[0] for x in anchors]
 def mapping(b):
  x=mappings[bisect.bisect_right(bs,b)-1]
  if not x['file'].endswith('.bpf.c'):
   x=next((y for y in reversed(mappings[:bisect.bisect_right(bs,b)]) if y['file'].endswith('.bpf.c')),x)
  if len(occurrences[x['source']])==1:ln=occurrences[x['source']][0]
  else:
   a=anchors[max(0,bisect.bisect_right(ans,x['line'])-1)];ln=x['line']-(a[0]-a[1])
  return dict(P=hex(labels[bisect.bisect_right(lns,ln)-1][1]),source=x['source']) if x['file'].endswith('.bpf.c') else dict(P=None,source=x['source'])
 print('refusal mapping',mapping(17563))
 wanted={0x62b,0xb3d,0xbb7,0xbc3,0xa01,0xa20}
 windows=[]
 for i in ins:
  m=mapping(i['B'])
  if m['P'] and int(m['P'],16) in wanted:windows.append(dict(i,**m))
 selected=[]
 log=Path('/workspaces/kprog-raw/xtetlimit177/candidate2-load-post-13aOPX/x86_kvm_corpus_20261201_164031_677736-post-13aOPX.log.gz')
 with gzip.open(log,'rt',errors='replace') as f:
  for l in f:
   z=re.match(r'(\d+):',l)
   if z:
    b=int(z[1]);m=mapping(b)
    if (m['P'] and int(m['P'],16) in wanted) or 17535<=b<=17566:selected.append(dict(B=b,**m,text=l.rstrip()))
 (raw/'instruction-evidence.json').write_text(json.dumps(dict(candidate='f6687ceabd0568705f4ccec49a22733044058215',request='post-13aOPX',instructions=windows,observations=selected),indent=2)+'\n')
 for pc in sorted(wanted):
  z=[x for x in selected if x['P']==hex(pc)];w=[x for x in windows if x['P']==hex(pc)]
  print(hex(pc),'B range',min(x['B'] for x in w),max(x['B'] for x in w),'logged',len(z))
 print('recorded observations',len(selected))
