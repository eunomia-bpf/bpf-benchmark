from pathlib import Path
from elftools.elf.elffile import ELFFile
import struct,collections,re,json
R=Path('/workspaces/kprog-raw/cptracee10')
p=Path('/workspaces/kprog-raw/cptracee8/gen-x86/x86_kvm_corpus_20261201_143829_608812-post-3EJcuD/trusted_x86.bpf.o')
with p.open('rb') as f:data=ELFFile(f).get_section_by_name('raw_tracepoint/trusted').data()
a=list(struct.iter_unpack('<BBhi',data));N=len(a);parents=[[] for _ in a];succ=[];uses=[0]*N;kills=[0]*N
for i,(op,rs,off,imm) in enumerate(a):
 d,s=rs&15,rs>>4;c=op&7;edges=[] if op==0x95 else [i+(2 if op==0x18 else 1)]
 if c in (5,6) and op not in (0x85,0x95):edges=[i+1+off]+([] if (op&0xf0)==0 else [i+1])
 edges=[t for t in edges if 0<=t<N];succ.append(edges)
 for t in edges:parents[t].append(i)
 if c in (1,2,3) and (s==10 if c==1 else d==10):
  w={0:4,8:2,16:1,24:8}[op&24];m=sum(1<<b for b in range(off+288,off+288+w) if 0<=b<8)
  if c==1:uses[i]=m
  else:kills[i]=m
live=[0]*N;q=collections.deque(range(N-1,-1,-1));queued=set(q)
while q:
 i=q.popleft();queued.remove(i);v=uses[i]
 for j in succ[i]:v|=live[j]&~kills[i]
 if live[i]!=v:
  live[i]=v
  for p in parents[i]:
   if p not in queued:q.append(p);queued.add(p)
targets=[139268,139307,139533,139740,139850,140422,140698];out=[]
for t in targets:
 front={}
 for b in range(8):
  seen=set();pending=[t];reads=[]
  while pending:
   i=pending.pop()
   if i in seen:continue
   seen.add(i)
   if uses[i]>>b&1:reads.append(i);continue
   if kills[i]>>b&1:continue
   pending.extend(succ[i])
  front[str(b)]=sorted(reads)
 out.append(dict(B=t,parents=parents[t],live_bytes=[b for b in range(8) if live[t]>>b&1],first_reads=front))
(R/'live-bytes.json').write_text(json.dumps(out,indent=2)+'\n')
for x in out:print(x['B'],'parents',x['parents'][:9],'live',x['live_bytes'],'first low reads',x['first_reads']['0'])
