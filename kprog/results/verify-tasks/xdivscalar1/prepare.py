import csv,json,sys,subprocess,hashlib
from pathlib import Path
sys.path.insert(0,'/workspaces/.agent-state/kprog-lanes/coordinator/tools')
from vindex import request_context
r=Path('/workspaces/kprog-raw/xdivscalar1'); w=Path('/var/tmp/kprog-worktrees/kprog-xdivscalar1')
rows=[x.split('\t') for x in (r/'requests.tsv').read_text().splitlines()]
base=json.loads((r/'baseline.json').read_text())
(r/'contexts').mkdir(exist_ok=True)
subprocess.run(['python3',str(w/'kprog/verify/inner_shapes.py'),str(r/'requests.tsv'),str(r/'verdicts/inner')],check=True,stdout=subprocess.DEVNULL)
sha=hashlib.sha256(Path('/workspaces/kprog-raw/verify-separate-20261201/bin/verify-b').read_bytes()).hexdigest()
records=[]; loads=[]
for row in rows:
 key=row[0]+'-'+row[2]; old=base[row[2]]; b=r/'gen'/key/'trusted_x86.bpf.o'
 retained=json.loads(old['context'])
 sf=r/'verdicts/inner'/(key+'.json')
 shapes=json.loads(sf.read_text()) if sf.exists() else {}
 ctx=request_context(row,json.loads((r/'gen'/key/'artifacts.json').read_text()),sha,shapes,resolved_globals=retained['globals'])
 cp=r/'contexts'/(key+'.json');cp.write_text(json.dumps(ctx,indent=2))
 cmp=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py',old['object'],str(b)],capture_output=True,text=True)
 rec=dict(request=row[2],app=row[1],B=str(b),context=str(cp),comparison=cmp.stdout.strip(),source_commit=json.loads((r/'gen'/key/'gen.json').read_text())['source_commit'],previous=old)
 if cmp.stdout.startswith('same') and ctx==retained:
  rec.update(status=old['verdict'],log=old['log'],mode='same-retained')
 else:
  q=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py','claim',str(b),str(cp),'xdivscalar1'],capture_output=True,text=True)
  rec.update(claim_rc=q.returncode,claim=q.stdout.strip(),claim_stderr=q.stderr.strip())
  if q.returncode==1: loads.append('\t'.join(row));rec.update(mode='first-load',status='pending')
  elif q.returncode==0:
   v=json.loads(q.stdout);rec.update(status=v['verdict'],log=v['log'],mode='index-retained')
  elif q.returncode==3:rec.update(status='deferred',mode='claim-busy')
  else:raise RuntimeError(q.stdout+q.stderr)
 print(row[2],rec['comparison'].split()[0],rec['mode'],rec['status'])
 records.append(rec)
(r/'records.json').write_text(json.dumps(records,indent=2))
(r/'load.tsv').write_text('\n'.join(loads)+ ('\n' if loads else ''))
