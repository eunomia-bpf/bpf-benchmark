from pathlib import Path
import json,hashlib,subprocess,sys,collections,os
R=Path('/workspaces/kprog-raw/xframe23');Q=Path('/workspaces/kprog-raw/xframe24');T=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools')
sys.path.insert(0,str(T));import vindex
candidate=(R/'lifetimes24-commit.txt').read_text().strip();base=json.loads((R/'baseline-index.json').read_text())
binary=Path('/workspaces/kprog-raw/verify-separate-20261201/bin/verify-b');bh=hashlib.sha256(binary.read_bytes()).hexdigest();counts=collections.Counter()
for row in [x.split('\t') for x in (R/'requests.tsv').read_text().splitlines()]:
 run,app,post=row[:3];key=run+'-'+post;dst=R/'gen'/key;done=R/'decisions'/(post+'.json')
 if done.exists() or not (dst/'gen.json').exists():continue
 g=json.loads((dst/'gen.json').read_text())
 if g.get('status')!='generated' or g.get('source_commit')!=candidate or g.get('source_commit_end')!=candidate:continue
 obj=dst/'trusted_x86.bpf.o';art=json.loads((dst/'artifacts.json').read_text());shape=Path('/workspaces/kprog-raw/verify-baseline-20261202/inner')/(key+'.json')
 context=vindex.request_context(row,art,bh,json.loads(shape.read_text()) if shape.exists() else {})
 cp=Q/(post+'-context.json');cp.write_text(json.dumps(context,indent=2))
 p=subprocess.run(['python3',str(T/'vindex.py'),'lookup',str(obj),str(cp)],stdin=subprocess.DEVNULL,capture_output=True,text=True)
 if p.returncode:counts['lookup-pending']+=1;continue
 retained=json.loads(p.stdout);comparisons=[]
 for old in base[post]['records'][:1]:
  oldobj=Path(old['object'])
  if not oldobj.exists() and not Path(str(oldobj)+'.zst').exists():continue
  q=subprocess.run(['python3',str(T/'bsame.py'),str(oldobj),str(obj)],stdin=subprocess.DEVNULL,capture_output=True,text=True,check=True)
  comparisons.append(dict(retained=old,comparison=q.stdout.strip()))
 rec=dict(post=post,app=app,key=key,source_commit=candidate,generation=g,mode='retained-index',verdict=retained['verdict'],retained=retained,comparisons=comparisons,context=str(cp),lookup=p.stdout)
 try:
  with done.open('x') as f:json.dump(rec,f,indent=2)
  counts[retained['verdict']]+=1
 except FileExistsError:counts['concurrent-record']+=1
(Q/'ready25-summary.json').write_text(json.dumps(dict(counts),indent=2));print('indexed candidate records',dict(counts))
