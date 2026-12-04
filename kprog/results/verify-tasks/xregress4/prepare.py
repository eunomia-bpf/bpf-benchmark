import sys,json,hashlib,subprocess
from pathlib import Path
sys.path.insert(0,'/workspaces/.agent-state/kprog-lanes/coordinator/tools')
import vindex
d=Path(sys.argv[1]);base=d.parent;rows=[l.split('\t') for l in (base/'requests.tsv').read_text().splitlines()]
inner=d/'inner';inner.mkdir(exist_ok=True)
subprocess.run(['python3','/var/tmp/kprog-worktrees/kprog-xregress4/kprog/verify/inner_shapes.py',str(base/'requests.tsv'),str(inner)],check=True,stdin=subprocess.DEVNULL)
sha=hashlib.sha256(Path('/workspaces/kprog-raw/verify-separate-20261201/bin/verify-b').read_bytes()).hexdigest()
records=[];todo=[]
for row in rows:
 key=row[0]+'-'+row[2];new=d/'gen'/key/'trusted_x86.bpf.o'
 if not new.exists():continue
 old=Path('/workspaces/kprog-raw/xregress3/loop-tags/gen')/key/'trusted_x86.bpf.o'
 for candidate in ('copy-cells','nibble-cells','two-phase-cells','readonly-cells','identity-cells'):
  if candidate == d.name:break
  possible=base/candidate/'gen'/key/'trusted_x86.bpf.o'
  if possible.exists():old=possible
 c=subprocess.run(['python3',str(vindex.BSAME),str(old),str(new)],stdin=subprocess.DEVNULL,capture_output=True,text=True)
 if c.returncode not in (0,1):raise RuntimeError(c.stderr)
 art=json.loads((new.parent/'artifacts.json').read_text());shapes=json.loads((inner/(key+'.json')).read_text())
 ctx=vindex.request_context(row,art,sha,shapes);vindex.load_inputs(ctx)
 cp=d/'contexts'/(key+'.json');cp.parent.mkdir(exist_ok=True);cp.write_text(json.dumps(ctx,indent=2))
 claim=subprocess.run(['python3',str(vindex.__file__),'claim',str(new),str(cp),'xregress4'],stdin=subprocess.DEVNULL,capture_output=True,text=True)
 if claim.returncode not in (0,1,3):raise RuntimeError(claim.stdout+claim.stderr)
 rec=dict(post=row[2],old=str(old),new=str(new),comparison=c.stdout.strip(),index=json.loads(claim.stdout))
 if claim.returncode==1:todo.append('\t'.join(row));rec['status']='first-load-claimed'
 elif claim.returncode==0:rec['status']='retained'
 else:rec['status']='deferred'
 records.append(rec);print(row[2],rec['comparison'],rec['status'],flush=True)
(d/'comparisons.json').write_text(json.dumps(records,indent=2));(d/'load.tsv').write_text('\n'.join(todo)+'\n' if todo else '')
