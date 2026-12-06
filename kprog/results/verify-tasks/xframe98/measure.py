import gzip,json,sys,time,subprocess,resource,os,re
from pathlib import Path
r=Path('/workspaces/kprog-raw/xframe98');s=Path('/var/tmp/kprog-tmp/xframe98');w=Path('/var/tmp/kprog-worktrees/kprog-xframe95')
sys.path.insert(0,str(w/'kprog'));import verifier_shaping as v
original_lifetimes=v.rematerialize_frame_lifetimes
plan_stages=[]
def plan_profile(frame,event,arg):
 if event != 'return' or frame.f_code is not original_lifetimes.__code__: return
 f=frame.f_locals
 if 'plans' not in f: return
 plans=f['plans'];roots=f['roots']
 rejected=[c for c,_ in plans if c['slot'] in roots]
 selected=[c for c,_ in plans if c['slot'] not in roots]
 evidence=[]
 for c in rejected:
  n=c['store']['block'];i=c['store']['index']
  evidence.append(dict(change=c,instructions=f['blocks'][n]['lines'][max(0,i-4):i+1]))
 plan_stages.append(dict(symbols_only=f['symbols_only'],candidates=len(plans),selected=len(selected),retained_source_cells=sorted({c['slot'] for c in rejected}),rejected=evidence,changes=selected))
 (r/'plan-evidence.json').write_text(json.dumps(plan_stages,indent=2)+'\n')
def lifetime_stage(*args,**kwargs):
 sys.setprofile(plan_profile)
 try:return original_lifetimes(*args,**kwargs)
 finally:sys.setprofile(None)
v.rematerialize_frame_lifetimes=lifetime_stage
start=time.time();commit=subprocess.check_output(['git','-C',str(w),'rev-parse','HEAD'],text=True).strip()
source=Path('/workspaces/kprog-raw/xframe93/input.mir.gz')
text=gzip.open(source,'rt').read()
before=s/'input.mir';before.write_text(text);del text
peaks=[];stages=[];original_reuse=v.reuse_frame_storage
for name in ['rematerialize_comparison_spills','rematerialize_frame_values','narrow_byte_frame_lifetimes']:
 fn=getattr(v,name)
 def stage(*args,_fn=fn,_name=name,**kwargs):
  t=time.time();result=_fn(*args,**kwargs)
  item=dict(stage=_name,options=kwargs,seconds=time.time()-t,changes=len(result[1]));stages.append(item)
  (r/'stages.json').write_text(json.dumps(stages,indent=2)+'\n');print(json.dumps(item),flush=True)
  return result
 setattr(v,name,stage)
def profile(frame,event,arg):
 if event!='return' or frame.f_code is not original_reuse.__code__:return
 f=frame.f_locals
 if 'after' not in f:return
 N=f['half_count'];mask=f['cell_mask'];peak=None
 for n,seq in f['effects'].items():
  live=f['after'][n]
  for op,(store,halves,bit) in reversed(list(enumerate(seq))):
   cells=(live|live>>N)&mask;count=cells.bit_count()
   if peak is None or count>peak['cells']:
    peak=dict(block=n,index=f['positions'][n][op],cells=count,word_cells=sum(f['sizes'][slot]!=1 for j,slot in enumerate(f['slots']) if cells&(1<<j)),byte_cells=sum(f['sizes'][slot]==1 for j,slot in enumerate(f['slots']) if cells&(1<<j)),slots=[slot for j,slot in enumerate(f['slots']) if cells&(1<<j)])
   live=live&~halves if store else live|halves
 peaks.append(peak)
 evidence=dict(peak=peak,block=f['blocks'][peak['block']]['lines'],word_colors=len(set(f['colors'].values())),word_objects=len(f['word_indices']),total_objects=len(f['slots']))
 (r/'instruction-evidence.json').write_text(json.dumps(evidence,indent=2)+'\n')
 names=['slots','sizes','neighbors','word_indices','colors','saturated','mapping','offsets','representatives']
 (r/'measurement-graph.json').write_text(json.dumps({k:f[k] for k in names})+'\n')
def reuse(*args,**kwargs):
 (s/'pre-reuse.mir').write_text(args[0])
 sys.setprofile(profile)
 try:return original_reuse(*args,**kwargs)
 finally:sys.setprofile(None)
v.reuse_frame_storage=reuse
notes=[];text,packing=v.automatic(before,notes,comparison_spills=True)
(r/'peak.json').write_text(json.dumps(peaks,indent=2)+'\n')
(s/'candidate.packed.mir').write_text(text);del text
(r/'normalizations.json').write_text(json.dumps(notes,indent=2)+'\n')
with (r/'layout.log').open('w') as log:
 p=subprocess.run(['llc-18','-O1','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-start-before=prologepilog','-stop-after=prologepilog',str(s/'candidate.packed.mir'),'-o',str(s/'candidate.layout.mir')],stdin=subprocess.DEVNULL,stdout=log,stderr=log)
report=dict(request='post-0s9h2j',commit=commit,pid=os.getpid(),layout_exit=p.returncode,byte_lifetimes=sum(len(n.get('byte_frame_lifetimes',[])) for n in notes),comparison_lifetimes=sum(len(n.get('comparison_spills',[])) for n in notes),local_lifetimes=sum(len(n.get('local_word_lifetimes',[])) for n in notes),address_lifetimes=sum(len(n.get('frame_addresses',[])) for n in notes),seconds=time.time()-start,max_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
if not p.returncode:
 frames=[int(m[1]) for l in (s/'candidate.layout.mir').open() if (m:=re.match(r'  stackSize: +(\d+)',l))];report.update(frames=frames,rounded_chain=sum((x+31)//32*32 for x in frames))
(r/'measurement.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
