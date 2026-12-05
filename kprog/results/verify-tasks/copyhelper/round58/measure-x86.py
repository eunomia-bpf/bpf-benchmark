import sys,json,re,subprocess
from pathlib import Path
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-copyhelper58/kprog');import verifier_shaping as v
from webs import split_webs
raw=Path('/workspaces/kprog-raw/copyhelper58');scratch=Path('/var/tmp/kprog-tmp/copyhelper58');records=[]
for key in (raw/'gen-x86').iterdir():
 if not (key/'gen.json').exists():continue
 src=scratch/'x86'/key.name/'generated'/'trusted_x86.bpf.before.mir'
 for mode in ('webs','webs-narrow'):
  docs=src.read_text().split('\n---\n');notes=[]
  for i,doc in enumerate(docs):
   if 'body:             |' not in doc:continue
   doc,changes=split_webs(doc,v);notes.append(dict(document=i,webs=changes))
   if mode=='webs-narrow':doc,changes=v.narrow_scalar_storage(doc);notes[-1]['narrow']=changes
   docs[i]=doc
  p=scratch/(key.name+'-'+mode+'.mir');p.write_text('\n---\n'.join(docs));text,_=v.automatic(p);p.write_text(text);out=p.with_suffix('.frame.mir')
  c=['llc-18','-O1','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-start-before=prologepilog','-stop-after=prologepilog',str(p),'-o',str(out)]
  r=subprocess.run(c,capture_output=True,text=True,stdin=subprocess.DEVNULL);(raw/(key.name+'-'+mode+'.llc.log')).write_text(r.stdout+r.stderr);frames=list(map(int,re.findall(r'^  stackSize: +(\d+)',out.read_text(),re.M))) if r.returncode==0 else []
  records.append(dict(request=key.name,mode=mode,source=str(src),rc=r.returncode,frames=frames,notes=notes));print(key.name.split('post-')[-1],mode,frames,flush=True)
  (raw/'x86-webs.json').write_text(json.dumps(records,indent=2)+'\n')
