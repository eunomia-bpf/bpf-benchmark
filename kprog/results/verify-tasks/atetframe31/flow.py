from pathlib import Path
import inspect,sys,re,gzip,json,collections,time
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-atetframe31/kprog')
import verifier_shaping as v
src=inspect.getsource(v.local_u32_stores).replace('def local_u32_stores(body):','def transfer(body, incoming):').replace('known = set()','known = set(incoming)').replace("        if re.match(r'  bb\.\d+', line):\n            known.clear()\n",'').replace('return {slot for slot, scalar in stores.items() if scalar}','return known, stores')
ns=dict(vars(v));exec(src,ns);transfer=ns['transfer'];rows=[];R=Path('/workspaces/kprog-raw/atetframe31')
for req in ['BZEDvA','JJoagQ']:
 t=gzip.decompress((Path('/workspaces/kprog-raw/atetframe26/mir')/(req+'.mir.gz')).read_bytes()).decode();d=next(d for d in t.split('\n---\n') if 'body:             |' in d);head,body=d.split('body:             |',1);blocks=v.machine_blocks(body);parents={n:set() for n in blocks};entry=next(iter(blocks))
 for n,b in blocks.items():
  b['text']='\n'.join(b['lines'])
  for j in b['successors']:parents[j].add(n)
 reachable={entry};q=collections.deque([entry])
 while q:
  n=q.popleft()
  for j in blocks[n]['successors']:
   if j not in reachable:reachable.add(j);q.append(j)
 allregs=set(range(11));before={n:set(allregs) for n in reachable};after={n:set(allregs) for n in reachable};q=collections.deque(reachable);queued=set(q);visits=0
 while q:
  n=q.popleft();queued.remove(n);incoming=set(allregs) if n!=entry and parents[n]&reachable else set()
  for p in parents[n]&reachable:incoming&=after[p]
  before[n]=incoming;out,_=transfer(blocks[n]['text'],incoming);visits+=1
  if out!=after[n]:
   after[n]=out
   for j in set(blocks[n]['successors'])&reachable-queued:q.append(j);queued.add(j)
 stores={}
 for n in reachable:
  _,s=transfer(blocks[n]['text'],before[n])
  for k,val in s.items():stores[k]=stores.get(k,True) and val
 u32={k for k,val in stores.items() if val};local=v.local_u32_stores(body)
 row=dict(request='post-'+req,blocks=len(blocks),visits=visits,local_u32=sorted(local),flow_u32=sorted(u32),new_u32=sorted(u32-local));rows.append(row);(R/'flow.json').write_text(json.dumps(rows,indent=2)+'\n')
 print(req,'local',len(local),'flow',len(u32),'new',sorted(u32-local),flush=True)
 # Compile through the existing scalar-width transform using the stronger facts.
 old=v.local_u32_stores;v.local_u32_stores=lambda body:u32
 docs=t.split('\n---\n')
 for i,doc in enumerate(docs):
  if 'body:             |' not in doc:continue
  doc,narrowed=v.narrow_scalar_storage(doc);doc,reused=v.reuse_frame_storage(doc);docs[i],layout=v.prefer_loop_exit_fallthrough(doc)
 v.local_u32_stores=old
 p=Path('/var/tmp/kprog-tmp/atetframe31')/(req+'.flow.mir');p.write_text(v.compact_mir_debug('\n---\n'.join(docs)));row['narrowed']=narrowed
 (R/'flow.json').write_text(json.dumps(rows,indent=2)+'\n')
(R/'flow.rc').write_text('0\n')
