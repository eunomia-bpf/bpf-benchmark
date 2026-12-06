import gzip,json,re,subprocess,sys,time
from pathlib import Path
r=Path('/workspaces/kprog-raw/xframe79');s=Path('/var/tmp/kprog-tmp/xframe79');w=Path('/var/tmp/kprog-worktrees/kprog-xframe79');sys.path.insert(0,str(w/'kprog'));import verifier_shaping as v
t=time.time()
# Rebuild the cleaned predecessor intermediate from its retained compiler input.
import types
old=types.ModuleType('xframe73_shaping');old.__file__=str(w/'kprog/verifier_shaping.py');sys.modules[old.__name__]=old
code=subprocess.run(['git','show','76e3eae542:kprog/verifier_shaping.py'],cwd=w,stdin=subprocess.DEVNULL,capture_output=True,text=True,check=True).stdout
exec(compile(code,'git:76e3eae542:kprog/verifier_shaping.py','exec'),old.__dict__)
p=next(Path('/var/tmp/kprog-tmp/xframe75/generate').glob('**/*.before.mir'))
packed,ops=old.automatic(p,comparison_spills=True)
(s/'baseline.packed.mir').write_text(packed)
(r/'baseline-rebuild.json').write_text(json.dumps(dict(input=str(p),source='76e3eae542',bytes=len(packed),seconds=time.time()-t))+'\n')
del old,code,packed,ops
subprocess.run([sys.executable,str(r/'prove_halves.py'),str(w),str(s),str(r)],stdin=subprocess.DEVNULL,check=True)
orig=v.rematerialize_frame_lifetimes
def selected(head,blocks,private,refs,trace,load,store):return orig(head,blocks,private & {319,314},refs,trace,load,store)
v.rematerialize_frame_lifetimes=selected
docs=(s/'focused.packed.mir').read_text().split('\n---\n');changes=[]
for i,d in enumerate(docs):
 if 'body:             |' in d:
  d,c=v.rematerialize_frame_values(d,lifetimes=True);changes.extend(c);docs[i]=d
p=s/'combined.input.mir';p.write_text('\n---\n'.join(docs));packed,ops=v.automatic(p,comparison_spills=False)
(s/'combined.packed.mir').write_text(packed)
docs=packed.split('\n---\n');reuse=[]
for i,d in enumerate(docs):
 if 'body:             |' in d:docs[i],c=v.reuse_frame_storage(d);reuse.extend(c)
(s/'reused.packed.mir').write_text('\n---\n'.join(docs));(r/'focused-reuse.json').write_text(json.dumps(dict(reused=reuse,reconstruction=changes),indent=2)+'\n')
report=dict(reused=len(reuse),seconds=time.time()-t,layouts={})
for key in ('combined','reused'):
 with (r/(key+'-layout.log')).open('w') as log:q=subprocess.run(['llc-18','-O1','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-start-before=prologepilog','-stop-after=prologepilog',str(s/(key+'.packed.mir')),'-o',str(s/(key+'.layout.mir'))],stdin=subprocess.DEVNULL,stdout=log,stderr=log)
 item=dict(exit=q.returncode)
 if q.returncode==0:
  with (s/(key+'.layout.mir')).open() as f:frames=[int(m[1]) for l in f if (m:=re.match(r'  stackSize: +(\d+)',l))]
  item.update(frames=frames,rounded_chain=sum((x+31)//32*32 for x in frames))
 report['layouts'][key]=item
(r/'focused-measurement.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
