import json,re,sys,time
from pathlib import Path
r=Path('/workspaces/kprog-raw/xframe87');sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xframe87/kprog');import verifier_shaping as v
start=time.time();peaks=[]
def profile(frame,event,arg):
 if event!='return' or frame.f_code is not v.reuse_frame_storage.__code__:return
 f=frame.f_locals
 if 'after' not in f:return
 N=f['half_count'];mask=f['cell_mask'];peak=None
 for n,seq in f['effects'].items():
  live=f['after'][n]
  for op,(store,halves,bit) in reversed(list(enumerate(seq))):
   cells=(live|live>>N)&mask;count=cells.bit_count()
   if peak is None or count>peak['cells']:
    peak=dict(block=n,index=f['positions'][n][op],cells=count,slots=[slot for j,slot in enumerate(f['slots']) if cells&(1<<j)])
   live=live&~halves if store else live|halves
 peaks.append(peak)

text=Path('/var/tmp/kprog-tmp/xframe86/split/candidate.packed.mir').read_text()
for document in text.split('\n---\n'):
 if 'body:             |' not in document:continue
 sys.setprofile(profile);v.reuse_frame_storage(document);sys.setprofile(None)
(r/'predecessor-peak.json').write_text(json.dumps(peaks,indent=2)+'\n')
print(json.dumps(dict(peak_cells=[p['cells'] for p in peaks],sites=[(p['block'],p['index']) for p in peaks],seconds=time.time()-start)),flush=True)
