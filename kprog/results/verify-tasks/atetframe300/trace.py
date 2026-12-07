from pathlib import Path
from collections import deque
from bisect import bisect_right
import json,re,struct
from elftools.elf.elffile import ELFFile

R=Path('/workspaces/kprog-raw/atetframe300')
B=Path('/workspaces/kprog-raw/atetframe295/gen/arm64_qemu_corpus_19700101_000003_665543-post-JJoagQ/trusted_arm64.bpf.o')
with B.open('rb') as f:
 e=ELFFile(f); sec=next(s for s in e.iter_sections() if s['sh_flags']&4 and s['sh_size']>100000); data=sec.data()
ins=[struct.unpack_from('<BBhi',data,i) for i in range(0,len(data),8)]
src=Path('/var/tmp/kprog-tmp/atetframe283/candidate.bpf.c').read_text().splitlines()
native={};pc=None
for n,line in enumerate(src,1):
 m=re.match('arm64_l_([0-9a-f]+):',line)
 if m:pc='0x'+m[1]
 native[n]=pc
locs=json.loads(Path('/workspaces/kprog-raw/atetframe298/btf-lines.json').read_text())
keys=[x['B'] for x in locs]
dis={int(m[1]):line.strip() for line in Path('/var/tmp/kprog-tmp/atetframe300/retained-disassembly.txt').read_text().splitlines() if (m:=re.match(r'\s*(\d+):',line))}
def describe(i):
 l=locs[max(0,bisect_right(keys,i)-1)]
 return dict(B=i,P=native.get(l['line']),source=l['text'].strip(),instruction=dis.get(i))
def successors(i):
 op,r,off,imm=ins[i];cls=op&7;code=op&0xf0
 if cls in (5,6):
  if code==0x90:return []
  if code==0:return [i+1+(imm if cls==6 else off)]
  if code!=0x80:return [i+1,i+1+off]
 return [i+(2 if op==0x18 else 1)] if i+1<len(ins) else []
succ={i:[j for j in successors(i) if 0<=j<len(ins)] for i in range(len(ins))}
pred={i:[] for i in succ}
for i,js in succ.items():
 for j in js:pred[j].append(i)
width={0:4,8:2,16:1,24:8}
def access(i,slot):
 op,r,off,imm=ins[i];cls=op&7
 if cls==1 and r>>4==10:kind='read'
 elif cls in (2,3) and r&15==10:kind='write'
 else:return None
 w=width[op&24]
 overlap=set(range(off,off+w)) & set(range(-slot,-slot+8))
 return (kind,overlap) if overlap else None
def trace(start,slot,backward=False):
 todo=deque([(start,frozenset(range(-slot,-slot+8)),[])])
 seen=set();hits={};exits=[]
 while todo:
  i,live,path=todo.popleft();key=(i,live)
  if key in seen:continue
  seen.add(key); a=access(i,slot)
  if a and a[1]&live:
   kind,overlap=a
   if kind==('write' if backward else 'read'):
    hits.setdefault(i,dict(**describe(i),bytes=sorted(overlap&live),path=path[-12:]))
   if kind=='write':live=live-overlap
   if not backward and kind=='read':live=live-overlap
   if not live:continue
  nxt=pred[i] if backward else succ[i]
  if not nxt:exits.append(i)
  for j in nxt:todo.append((j,frozenset(live),path+[i] if len(path)<20 else path[-19:]+[i]))
 return dict(hits=list(hits.values()),visited=len(seen),exits=exits[:10])
out=dict(source_commit='93fe750aa9c47596260726dec96a005d861fe5b0',object=str(B),points={})
for point in (8204,8409):
 out['points'][str(point)]={}
 for slot in (280,344):
  out['points'][str(point)][str(slot)]=dict(reaching_definitions=trace(point,slot,True),following_reads=trace(point,slot))
(R/'slot-trace.json').write_text(json.dumps(out,indent=2)+'\n')
for point,slots in out['points'].items():
 for slot,v in slots.items():
  print(json.dumps(dict(point=point,slot=slot,definitions=[(x['B'],x['P']) for x in v['reaching_definitions']['hits']],reads=[(x['B'],x['P']) for x in v['following_reads']['hits']])))
