import sys,re,json,gzip,collections,time
from pathlib import Path
r=Path('/workspaces/kprog-raw/xframe81');sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xframe81/kprog');import verifier_shaping as v
start=time.time();a=json.loads(gzip.open(r/'byte-classification.json.gz','rt').read());slots=[x['slot'] for x in a];bits={s:1<<i for i,s in enumerate(slots)};N=len(slots);body=Path('/var/tmp/kprog-tmp/xframe79/combined.packed.mir').read_text().split('body:             |',1)[1];blocks=v.machine_blocks(body);parents={n:set() for n in blocks};effects={};uses={};kills={}
for n,b in blocks.items():
 for t in b['successors']:parents[t].add(n)
 read=write=0;seq=[]
 for i,l in enumerate(b['lines']):
  m=re.search(r'%stack\.(\d+), (\d+)',l)
  if not m or int(m[1]) not in bits:continue
  bit=bits[int(m[1])];store=l.lstrip().startswith('ST');wide=bool(re.search(r'\b(?:STD|STD_imm|LDD)\b',l));mask=(bit|bit<<N) if wide else bit<<N if int(m[2])>=4 else bit
  if not store and not re.search(r'= LD',l):continue
  seq.append((i,store,mask))
  if store:write|=mask
  else:read|=mask&~write
 effects[n]=seq;uses[n]=read;kills[n]=write
before=dict.fromkeys(blocks,0);after=dict(before);queue=collections.deque(blocks);queued=set(queue)
while queue:
 n=queue.popleft();queued.remove(n);live=0
 for t in blocks[n]['successors']:live|=before[t]
 after[n]=live;incoming=uses[n]|(live&~kills[n])
 if incoming!=before[n]:
  before[n]=incoming
  for p in parents[n]-queued:queue.append(p);queued.add(p)
live=after[195123]
for i,store,mask in reversed(effects[195123]):
 if i<=170:break
 live=live&~mask if store else live|mask
out=[]
for x in a:
 bit=bits[x['slot']];mask=(15 if live&bit else 0)|(240 if live&(bit<<N) else 0)
 if not mask:continue
 ds=[dict(d,byte_mask=d['byte_mask']&mask) for d in x['reaching'] if d['byte_mask']&mask];missing=[m for m in x['missing'] if m['byte_mask']&mask]
 out.append(dict(slot=x['slot'],live_byte_mask=mask,reaching=ds,missing=missing))
with gzip.open(r/'live-classification.json.gz','wt') as f:json.dump(out,f,indent=2)
summary=dict(block=195123,index=170,cells=len(out),full_cells=sum(x['live_byte_mask']==255 for x in out),low_only=sum(x['live_byte_mask']==15 for x in out),high_only=sum(x['live_byte_mask']==240 for x in out),definitions=sum(len(x['reaching']) for x in out),missing_cells=sum(bool(x['missing']) for x in out),seconds=time.time()-start)
(r/'live-classification-summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary))
