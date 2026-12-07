import csv,hashlib,json,os,subprocess,sys
from pathlib import Path
ROOT=Path('/var/tmp/kprog-worktrees/kprog-vfhist3')
RAW=Path('/workspaces/kprog-raw/vfhist3')
TOOLS=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools')
sys.path.insert(0,str(TOOLS));import vindex
rows=[s.split('\t') for s in (RAW/'requests.tsv').read_text().splitlines()]
inventory=json.loads((RAW/'inventory.json').read_text())
prior={x['key']:{'B':x['latest_indexed']['object'],'verdict':x['latest_indexed']['verdict'],'log':x['latest_indexed']['log']} for x in inventory}
state=json.loads((RAW/'current-checks.json').read_text()) if (RAW/'current-checks.json').exists() else {}
def run(args):
 p=subprocess.run([str(x) for x in args],stdin=subprocess.DEVNULL,capture_output=True,text=True)
 return {'exit':p.returncode,'stdout':p.stdout,'stderr':p.stderr}
def save(): (RAW/'current-checks.json').write_text(json.dumps(state,indent=2))
loader=Path('/workspaces/kprog-raw/verify-separate-20261201/bin/verify-b')
loader_sha=hashlib.sha256(loader.read_bytes()).hexdigest()
pending=[]
assert (ROOT/'kprog/verify/verify_guest.py').read_bytes()==Path('/workspaces/repository/kprog/verify/verify_guest.py').read_bytes()
for row in rows:
 key=row[0]+'-'+row[2]; g=RAW/'gen'/key
 if key in state: continue
 if not (g/'gen.json').exists(): continue
 generation=json.loads((g/'gen.json').read_text())
 rec=state.setdefault(key,{'generation':generation,'verify_commit':subprocess.check_output(['git','-C',str(ROOT),'rev-parse','HEAD'],stdin=subprocess.DEVNULL,text=True).strip()})
 if generation['status']!='generated': rec['status']='generation-error';save();continue
 B=g/'trusted_x86.bpf.o';old=prior[key]['B']
 rec['B']=str(B);rec['prior_B']=old
 comp=run(['python3',TOOLS/'bsame.py',old,B]);rec['comparison']=comp
 if comp['exit'] not in [0,1]:save();raise SystemExit('comparison error '+key)
 # bsame same retains the existing census verdict with zero claims or loads.
 if comp['stdout'].startswith('same '):rec.update(status='same',retained_verdict=prior[key]['verdict'],log=prior[key]['log']);save();continue
 shapes=json.loads((RAW/'inner'/f'{key}.json').read_text()) if (RAW/'inner'/f'{key}.json').exists() else {}
 art=json.loads((g/'artifacts.json').read_text());context=vindex.request_context(row,art,loader_sha,shapes)
 ctx=RAW/'contexts'/f'{key}.json';ctx.parent.mkdir(exist_ok=True);ctx.write_text(json.dumps(context,indent=2));rec['context']=str(ctx)
 lookup=run(['python3',TOOLS/'vindex.py','lookup',B,ctx]);rec['lookup']=lookup
 claim=run(['python3',TOOLS/'vindex.py','claim',B,ctx,'vfhist3']);rec['claim']=claim
 if claim['exit']==0:
  retained=json.loads(claim['stdout']);rec.update(status=retained['verdict'],retained=retained,log=retained['log'])
 elif claim['exit']==1:rec['status']='reserved';pending.append(row)
 elif claim['exit']==3:rec['status']='busy'
 else:save();raise SystemExit('claim error '+key)
 save()
if pending:
 batch=RAW/('loads-'+str(len(list(RAW.glob('loads-*')))+1));batch.mkdir()
 req=batch/'requests.tsv';req.write_text('\n'.join('\t'.join(r) for r in pending)+'\n')
 env=dict(os.environ,REQ=str(req),INNER=str(RAW/'inner'),CPUS='8-19',VCPUS='4',MEM='16G')
 with (batch/'guest.log').open('w') as log:
  p=subprocess.run(['bash',str(ROOT/'kprog/verify/run_guest.sh'),'3',str(RAW/'gen'),str(batch)],env=env,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
 for row in pending:
  key=row[0]+'-'+row[2];rec=state[key];result=batch/f'{key}.json';log=batch/f'{key}.log.gz'
  if not result.exists() or not log.exists():rec.update(status='load-unresolved',guest_rc=p.returncode);save();continue
  verdict=json.loads(result.read_text());status=verdict['status'];rec.update(status=status,load=verdict,log=str(log))
  rec['add']=run(['python3',TOOLS/'vindex.py','add',rec['B'],rec['context'],status,log,'vfhist3'])
  rec['summary']=run(['python3',TOOLS/'vlog.py',log]);save()
  if rec['add']['exit']!=0:raise SystemExit('index add error '+key)
print(json.dumps({k.split('-post-')[-1]:r['status'] for k,r in state.items()},sort_keys=True))
