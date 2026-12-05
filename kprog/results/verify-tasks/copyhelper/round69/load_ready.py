import sys,json,hashlib,subprocess,os,gzip
from pathlib import Path
root=Path('/var/tmp/kprog-worktrees/kprog-copyhelper69');raw=Path('/workspaces/kprog-raw/copyhelper69');gen=raw/'gen-x86';tools=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools')
sys.path.insert(0,str(tools));from vindex import request_context
loader=Path('/workspaces/kprog-raw/verify-separate-20261201/bin/verify-b');loader_sha=hashlib.sha256(loader.read_bytes()).hexdigest()
rows=[l.split('\t') for l in (raw/(sys.argv[1] if len(sys.argv)>1 else 'requests.tsv')).read_text().splitlines() if l]
os.chdir(root)
subprocess.run(['python3',str(root/'kprog/verify/inner_shapes.py'),str(raw/'requests.tsv'),str(raw/'inner')],stdin=subprocess.DEVNULL,check=True,stdout=subprocess.DEVNULL)
oldgen=Path('/workspaces/kprog-raw/copyhelper62/gen-x86');selected=[];claims=[];decisions=[]
for r in rows:
 key=r[0]+'-'+r[2];g=gen/key;p=g/'gen.json'
 if not p.exists():decisions.append(dict(request=r[2],status='generation-pending'));continue
 status=json.loads(p.read_text())
 if status.get('status')!='generated':decisions.append(dict(request=r[2],status=status));continue
 art=json.loads((g/'artifacts.json').read_text());b=Path(art['simulator_object']);old=oldgen/key/b.name
 if not old.exists():raise RuntimeError('missing retained B '+str(old))
 c=subprocess.run(['python3',str(tools/'bsame.py'),str(old),str(b)],capture_output=True,text=True,stdin=subprocess.DEVNULL);assert c.returncode==0,c.stderr
 (raw/(key+'.bsame.txt')).write_text(c.stdout)
 if c.stdout.startswith('same '):decisions.append(dict(request=r[2],status='same-retained',comparison=c.stdout.strip()));continue
 shapes=json.loads((raw/'inner'/(key+'.json')).read_text()) if (raw/'inner'/(key+'.json')).exists() else {}
 context=raw/(key+'.context.json');context.write_text(json.dumps(request_context(r,art,loader_sha,shapes),indent=2))
 claim=subprocess.run(['python3',str(tools/'vindex.py'),'claim',str(b),str(context),'copyhelper69'],capture_output=True,text=True,stdin=subprocess.DEVNULL)
 (raw/(key+'.claim.txt')).write_text(claim.stdout+claim.stderr)
 if claim.returncode==0:decisions.append(dict(request=r[2],status='retained-index',record=claim.stdout.strip()));continue
 if claim.returncode==3:decisions.append(dict(request=r[2],status='reserved',record=claim.stdout.strip()));continue
 if claim.returncode!=1:raise RuntimeError('claim error '+claim.stdout+claim.stderr)
 selected.append(r);claims.append((key,b,context));decisions.append(dict(request=r[2],status='claimed'))
raw.joinpath('verify-source.txt').write_text(subprocess.check_output(['git','-C','/workspaces/repository','rev-parse','HEAD'],text=True))
raw.joinpath('load-decisions.json').write_text(json.dumps(decisions,indent=2))
if not selected:
 print(json.dumps(decisions));sys.exit(0)
req=raw/'load-requests.tsv';req.write_text(''.join('\t'.join(r)+'\n' for r in selected));out=raw/('loads-'+selected[0][2]);assert not out.exists(),out
out.mkdir();env=dict(os.environ,REQ=str(req),INNER=str(raw/'inner'),CPUS='8-10',VCPUS='3')
with raw.joinpath(out.name+'.guest.log').open('w') as log:
 p=subprocess.run(['bash',str(root/'kprog/verify/run_guest.sh'),str(len(selected)),str(gen),str(out)],env=env,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
results=[]
for key,b,context in claims:
 f=out/(key+'.json')
 if not f.exists():results.append(dict(request=key,status='no-verdict',guest_exit=p.returncode));continue
 r=json.loads(f.read_text());status=r.get('status')
 if status in ('accepted','refused'):
  add=subprocess.run(['python3',str(tools/'vindex.py'),'add',str(b),str(context),status,str(out/(key+'.log.gz')),'copyhelper69'],capture_output=True,text=True,stdin=subprocess.DEVNULL);raw.joinpath(key+'.add.txt').write_text(add.stdout+add.stderr);assert add.returncode==0,add.stderr
 results.append(r)
raw.joinpath(out.name+'.results.json').write_text(json.dumps(results,indent=2));print(json.dumps(results),flush=True)
