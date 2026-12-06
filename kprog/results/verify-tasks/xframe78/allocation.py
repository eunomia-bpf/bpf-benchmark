import collections,json,re,sys,time
from pathlib import Path
r=Path('/workspaces/kprog-raw/xframe78');s=Path('/var/tmp/kprog-tmp/xframe78')
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xframe78/kprog');import verifier_shaping as v
report=[]
def profile(frame,event,arg):
 if event!='return' or frame.f_code is not v.reuse_frame_storage.__code__:return
 f=frame.f_locals
 slots=f['slots'];sizes=f['sizes'];neighbors=f['neighbors'];full=f['full_mask'];entry=f['entry'];initialized=f['initialized'];parents=f['parents'];bits=f['bits']
 unknown=[];counts=collections.Counter();first={}
 for n,b in f['blocks'].items():
  current=full if parents[n] and n!=entry else 0
  for p in parents[n]:current &= initialized[p]
  for i,line in enumerate(b['lines']):
   m=f['access'].fullmatch(line)
   if not m:continue
   slot=int(m[1] or m[2]);bit=bits.get(slot,0)
   if not bit:continue
   store=m[1] is not None;counts[slot]+=1;first.setdefault(slot,dict(block=n,index=i))
   complete=store and (sizes[slot]==4 or line.lstrip().startswith(('STD ','STD_imm ')))
   if complete:current |= bit
   elif not store and not current & bit:unknown.append(dict(slot=slot,block=n,index=i))
 pinned={x['slot'] for x in unknown}
 cell=[dict(slot=slot,bytes=sizes[slot],degree=neighbors[j].bit_count(),references=counts[slot],first_reference=first.get(slot),missing_full_definition=slot in pinned) for j,slot in enumerate(slots)]
 clique=[]
 for j in sorted(range(len(slots)),key=lambda j:-neighbors[j].bit_count()):
  if all(neighbors[j] & (1<<k) for k in clique):clique.append(j)
 report.append(dict(eligible_cells=len(slots),eligible_bytes=sum(sizes[x] for x in slots),excluded=sorted(set(f['declarations'])-set(slots)),mapping=arg[1],clique_slots=[slots[j] for j in clique],clique_bytes=sum(sizes[slots[j]] for j in clique),missing_full_definitions=unknown,cells=sorted(cell,key=lambda x:(-x['bytes'],-x['degree'],x['slot']))))
text=(s/'combined.packed.mir').read_text()
for doc in text.split('\n---\n'):
 if 'body:             |' in doc:
  sys.setprofile(profile);v.reuse_frame_storage(doc);sys.setprofile(None)
(r/'allocation-evidence.json').write_text(json.dumps(report,indent=2)+'\n')
for x in report:print(json.dumps({k:x[k] for k in ['eligible_cells','eligible_bytes','excluded','mapping','clique_bytes','clique_slots']}))
