import sys,json,hashlib,subprocess
from pathlib import Path
sys.path.insert(0,'/workspaces/.agent-state/kprog-lanes/coordinator/tools')
import vindex
d=Path(sys.argv[1]); base=d.parent; rows=[l.split('\t') for l in (base/'requests.tsv').read_text().splitlines()]
inner=d/'inner';inner.mkdir(exist_ok=True)
subprocess.run(['python3','/var/tmp/kprog-worktrees/kprog-xregress3/kprog/verify/inner_shapes.py',str(base/'requests.tsv'),str(inner)],check=True,stdin=subprocess.DEVNULL)
sha=hashlib.sha256(Path('/workspaces/kprog-raw/verify-separate-20261201/bin/verify-b').read_bytes()).hexdigest()
records=[]; todo=[]
for row in rows:
 key=row[0]+'-'+row[2];new=d/'gen'/key/'trusted_x86.bpf.o'
 if not new.exists(): continue
 oldbase='/workspaces/kprog-raw/xhelparg8/round21/gen' if row[2] in ('post-GGEWu5','post-q5UtGl') else '/workspaces/kprog-raw/xbig/xbig8/gen'
 if d.name=='master-tags': oldbase=str(base/'explicit-tags/gen')
 if d.name=='folded-tags': oldbase=str(base/'master-tags/gen')
 if d.name=='loop-tags': oldbase=str(base/'folded-tags/gen')
 old=Path(oldbase)/key/'trusted_x86.bpf.o'
 c=subprocess.run(['python3',str(vindex.BSAME),str(old),str(new)],stdin=subprocess.DEVNULL,capture_output=True,text=True)
 if c.returncode not in (0,1):raise RuntimeError(c.stderr)
 art=json.loads((new.parent/'artifacts.json').read_text())
 shapes=json.loads((inner/(key+'.json')).read_text())
 ctx=vindex.request_context(row,art,sha,shapes);vindex.load_inputs(ctx)
 cp=d/'contexts'/(key+'.json');cp.parent.mkdir(exist_ok=True);cp.write_text(json.dumps(ctx,indent=2))
 p=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py','lookup',str(new),str(cp)],stdin=subprocess.DEVNULL,capture_output=True,text=True)
 if p.returncode not in (0,1): raise RuntimeError(p.stdout+p.stderr)
 rec=dict(post=row[2],old=str(old),new=str(new),comparison=c.stdout.strip(),index=json.loads(p.stdout))
 if c.stdout.startswith('same') or p.returncode==0:rec['status']='retained'
 else:todo.append('\t'.join(row))
 records.append(rec);print(rec,flush=True)
(d/'comparisons.json').write_text(json.dumps(records,indent=2))
(d/'load.tsv').write_text('\n'.join(todo)+'\n' if todo else '')
