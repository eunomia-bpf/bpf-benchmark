import sys,types,subprocess,re,json
from pathlib import Path
w=Path('/var/tmp/kprog-worktrees/kprog-xregress3');sys.path.insert(0,str(w/'kprog'))
rev=subprocess.check_output(['git','-C',str(w),'rev-parse','master'],text=True).strip()
m=types.ModuleType('reuse_snapshot');m.__file__=str(w/'kprog/verifier_shaping.py')
exec(compile(subprocess.check_output(['git','-C',str(w),'show',rev+':kprog/verifier_shaping.py'],text=True),m.__file__,'exec'),m.__dict__)
out=Path('/var/tmp/kprog-tmp/xregress3/reuse-preflight');out.mkdir(parents=True,exist_ok=True)
records=[]
for p in Path('/workspaces/kprog-raw/xregress3/head/mir').glob('*/*.packed.mir'):
 docs=p.read_text().split('\n---\n');count=0
 for i,d in enumerate(docs):
  if 'body:             |' in d:
   docs[i],c=m.reuse_frame_storage(d);count+=len(c)
 tmp=out/(p.parent.name+'.mir');after=tmp.with_suffix('.after.mir')
 tmp.write_text('\n---\n'.join(docs))
 subprocess.run(['llc-18','-O1','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-start-before=prologepilog','-stop-after=prologepilog',str(tmp),'-o',str(after)],check=True,stdin=subprocess.DEVNULL)
 frames=list(map(int,re.findall(r'\n  stackSize: +(\d+)',after.read_text())))
 rec=dict(post=p.parent.name,reused=count,frames=frames);print(rec,flush=True);records.append(rec)
Path('/workspaces/kprog-raw/xregress3/reuse-preflight.json').write_text(json.dumps(dict(master=rev,records=records),indent=2))
