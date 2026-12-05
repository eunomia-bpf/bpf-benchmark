from pathlib import Path
from elftools.elf.elffile import ELFFile
import struct,json,re,gzip,sys,hashlib,bisect
sys.setrecursionlimit(100000)
D=Path('/workspaces/kprog-raw/achain12');P=next(Path('/workspaces/kprog-raw/achain8/candidate').glob('*/trusted_arm64.bpf.o'))
source=gzip.open('/workspaces/kprog-raw/achain10/post-pG39bL.c.gz','rt').read().splitlines();linemap=[];previous=None
for line in source:
 m=re.search(r'/\* (0x[0-9a-f]+): (.+?) \*/',line)
 if m:previous=m[1]
 linemap.append(previous)
with P.open('rb') as f:
 e=ELFFile(f);bt=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',bt);strings=bt[h[3]+h[6]:h[3]+h[6]+h[7]]
 def st(i):return strings[i:strings.index(b'\0',i)].decode()
 x=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIIIII',x);pos=h[3]+h[6];end=pos+h[7];size=struct.unpack_from('<I',x,pos)[0];pos+=4;sections={}
 while pos<end:
  sec,num=struct.unpack_from('<II',x,pos);pos+=8;rows=[]
  for _ in range(num):
   off,fn,line,lc=struct.unpack_from('<IIII',x,pos);pos+=size;ln=lc>>10
   rows.append(dict(B=off//8,line=ln,text=st(line),P=linemap[ln-1] if 0<ln<=len(linemap) else None))
  sections[st(sec)]=rows
 main='kprobe/trusted';raw=e.get_section_by_name(main).data();succ={};opcodes={}
 for b in range(len(raw)//8):
  code,regs,off,imm=struct.unpack_from('<BBhi',raw,8*b);opcodes[b]=code;fall=b+(2 if code==0x18 else 1)
  if code&7 in (5,6):
   op=code&0xf0
   if op==0x90:out=[]
   elif op==0x80:out=[fall]
   elif op==0:out=[b+1+(imm if code&7==6 else off)]
   else:out=[b+1+off,fall]
  else:out=[fall]
  succ[b]=[n for n in out if n<len(raw)//8]
 idx={};low={};stk=[];on=set();comps=[]
 def visit(v):
  idx[v]=low[v]=len(idx);stk.append(v);on.add(v)
  for w in succ[v]:
   if w not in idx:visit(w);low[v]=min(low[v],low[w])
   elif w in on:low[v]=min(low[v],idx[w])
  if low[v]==idx[v]:
   c=[]
   while True:
    w=stk.pop();on.remove(w);c.append(w)
    if w==v:break
   comps.append(c)
 visit(0)
 targets={};bs=[r['B'] for r in sections[main]]
 for a in ('0xd50','0xd54','0xd58','0x2a18','0x2a28','0x2a30','0x2a38','0x34d4','0x34f0','0x3544','0x3550','0x3554','0x3558'):
  rows=[r for r in sections[main] if r['P']==a];targets[a]=rows
  print(a,'B mappings:',','.join(str(r['B']) for r in rows[:12]),'records='+str(len(rows)))
 hotspot=[]
 for n in (19299,19372,19373):
  c=next(c for c in comps if n in c);r=sections[main][bisect.bisect_right(bs,n)-1]
  hotspot.append(dict(B=n,scc_size=len(c),self_edge=n in succ[n],mapping=r));print('B'+str(n),'SCC',len(c),'P',r['P'],'self_edge',n in succ[n])
 (D/'B-mapping.json').write_text(json.dumps(dict(B=str(P),B_sha256=hashlib.sha256(P.read_bytes()).hexdigest(),main_instruction_slots=len(raw)//8,targets=targets,hotspots=hotspot),indent=2)+'\n')
