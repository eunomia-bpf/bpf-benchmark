import faulthandler
faulthandler.dump_traceback_later(60,repeat=True)
import json,re,sys,time,subprocess
from pathlib import Path
r=Path('/workspaces/kprog-raw/xframe84/measurement');s=Path('/var/tmp/kprog-tmp/xframe84/measurement');w=Path('/var/tmp/kprog-worktrees/kprog-xframe81');sys.path.insert(0,str(w/'kprog'));import verifier_shaping as v
start=time.time();source=Path('/var/tmp/kprog-tmp/xframe79/combined.packed.mir');text=source.read_text();docs=text.split('\n---\n');changes=[];peaks=[]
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
for i,doc in enumerate(docs):
 if 'body:             |' not in doc:continue
 docs[i],c=v.rematerialize_frame_values(doc,lifetimes=True);changes.extend(c)
(r/'rematerialization.json').write_text(json.dumps(changes,indent=2)+'\n');print('rematerialized',len(changes),flush=True)
p=s/'reconstructed.mir';p.write_text('\n---\n'.join(docs));del text
for i,doc in enumerate(docs):
 if 'body:             |' not in doc:continue
 sys.setprofile(profile);docs[i],c=v.reuse_frame_storage(doc);sys.setprofile(None)
 (r/'storage-changes.json').write_text(json.dumps(c,indent=2)+'\n')
(r/'peak.json').write_text(json.dumps(peaks,indent=2)+'\n');p=s/'candidate.packed.mir';p.write_text('\n---\n'.join(docs));print('peak',peaks,flush=True)
with (r/'layout.log').open('w') as log:q=subprocess.run(['llc-18','-O1','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-start-before=prologepilog','-stop-after=prologepilog',str(p),'-o',str(s/'candidate.layout.mir')],stdin=subprocess.DEVNULL,stdout=log,stderr=log)
report=dict(request='post-0s9h2j',rematerialized=len(changes),peak=peaks,layout_exit=q.returncode)
if not q.returncode:
 with (s/'candidate.layout.mir').open() as f:frames=[int(m[1]) for l in f if (m:=re.match(r'  stackSize: +(\d+)',l))]
 report.update(frames=frames,rounded_chain=sum((x+31)//32*32 for x in frames))
report['seconds']=time.time()-start;(r/'measurement.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
