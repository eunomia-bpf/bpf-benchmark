import gzip,json,sys,time,subprocess,resource
from pathlib import Path
r=Path('/workspaces/kprog-raw/xframe92');s=Path('/var/tmp/kprog-tmp/xframe92');w=Path('/var/tmp/kprog-worktrees/kprog-xframe90')
sys.path.insert(0,str(w/'kprog'));import verifier_shaping as v
start=time.time();source=Path('/workspaces/kprog-raw/xframe75/mir/x86_kvm_corpus_20261201_164031_677736-post-0s9h2j/trusted_x86.bpf.before.mir.gz')
text=gzip.open(source,'rt').read();before=s/'input.mir';before.write_text(text);del text
peaks=[]; predicate_evidence=[]
def profile(frame,event,arg):
 if event=='return' and frame.f_code.co_name=='predicate' and frame.f_locals.get('n')==188125 and frame.f_locals.get('i')==3:
  predicate_evidence.append(dict(block=188125,index=3,expression=repr(arg)))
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
sys.setprofile(profile)
notes=[];text,packing=v.automatic(before,notes,comparison_spills=True)
sys.setprofile(None)
(r/'predicate-evidence.json').write_text(json.dumps(predicate_evidence,indent=2)+'\n')
(r/'peak.json').write_text(json.dumps(peaks,indent=2)+'\n')
(s/'candidate.packed.mir').write_text(text);del text
(r/'normalizations.json').write_text(json.dumps(notes,indent=2)+'\n')
comparisons=[c for n in notes for c in n.get('comparison_spills',[])]
print('comparison lifetimes',len(comparisons),'elapsed',time.time()-start,flush=True)
with (r/'layout.log').open('w') as log:p=subprocess.run(['llc-18','-O1','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-start-before=prologepilog','-stop-after=prologepilog',str(s/'candidate.packed.mir'),'-o',str(s/'candidate.layout.mir')],stdin=subprocess.DEVNULL,stdout=log,stderr=log)
import re
report=dict(request='post-0s9h2j',layout_exit=p.returncode,comparison_lifetimes=len(comparisons),seconds=time.time()-start,max_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
if not p.returncode:
 frames=[int(m[1]) for l in (s/'candidate.layout.mir').open() if (m:=re.match(r'  stackSize: +(\d+)',l))];report.update(frames=frames,rounded_chain=sum((x+31)//32*32 for x in frames))
(r/'measurement.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
