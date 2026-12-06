import collections,json,re,sys,time
from pathlib import Path
r=Path('/workspaces/kprog-raw/xframe79');s=Path('/var/tmp/kprog-tmp/xframe79')
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xframe79/kprog');import verifier_shaping as v
report=[]
def profile(frame,event,arg):
 if event!='return' or frame.f_code is not v.reuse_frame_storage.__code__:return
 f=frame.f_locals
 if 'neighbors' not in f:return
 slots=f['slots'];sizes=f['sizes'];neighbors=f['neighbors'];full=f['full_mask'];entry=f['entry'];initialized=f['initialized'];parents=f['parents'];bits=f['bits'];N=f['half_count']
 unknown=[];counts=collections.Counter();first={};half_reads=collections.Counter()
 for n,b in f['blocks'].items():
  current=full if parents[n] and n!=entry else 0
  for p in parents[n]:current &= initialized[p]
  for i,line in enumerate(b['lines']):
   m=f['access'].fullmatch(line)
   if not m:continue
   slot=int(m[1] or m[3]);bit=bits.get(slot,0)
   if not bit:continue
   store=m[1] is not None;counts[slot]+=1;first.setdefault(slot,dict(block=n,index=i))
   width=8 if re.search(r'\b(?:STD|STD_imm|LDD)\b',line) else 4
   offset=int(m[2] or m[4]);halves=bit|(bit<<N) if width==8 else bit<<(N if offset else 0)
   if store:current |= halves
   else:
    half_reads[slot]+=1
    if halves & ~current:unknown.append(dict(slot=slot,block=n,index=i,offset=offset,width=width,missing_low=bool(halves & ~current & bit),missing_high=bool(halves & ~current & (bit<<N))))
 pinned={x['slot'] for x in unknown}
 cells=[dict(slot=slot,bytes=sizes[slot],degree=neighbors[j].bit_count(),references=counts[slot],first_reference=first.get(slot),missing_observed_definition=slot in pinned) for j,slot in enumerate(slots)]
 clique=[]
 for j in sorted(range(len(slots)),key=lambda j:-neighbors[j].bit_count()):
  if all(neighbors[j] & (1<<k) for k in clique):clique.append(j)
 report.append(dict(eligible_cells=len(slots),eligible_bytes=sum(sizes[x] for x in slots),excluded=sorted(set(f['declarations'])-set(slots)),mapping=arg[1],clique_slots=[slots[j] for j in clique],clique_bytes=sum(sizes[slots[j]] for j in clique),missing_observed_definitions=unknown,cells=sorted(cells,key=lambda x:(-x['degree'],x['slot'])),target_cells=[dict(slot=slot,reads=half_reads[slot],missing_reads=sum(x['slot']==slot for x in unknown),first_missing=next((x for x in unknown if x['slot']==slot),None)) for slot in (246,264)]))
text=next(Path('/var/tmp/kprog-tmp/xframe78/generate').glob('**/*.before.mir')).read_text()
for doc in text.split('\n---\n'):
 if 'body:             |' in doc:
  sys.setprofile(profile);v.reuse_frame_storage(doc);sys.setprofile(None)
(r/'input-allocation-evidence.json').write_text(json.dumps(report,indent=2)+'\n')
for x in report:print(json.dumps({k:x[k] for k in ['eligible_cells','eligible_bytes','excluded','clique_bytes','target_cells']}))
