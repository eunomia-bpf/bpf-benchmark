import hashlib,json,os,subprocess,sys,time
from pathlib import Path
raw=Path('/workspaces/kprog-raw/xhelpertet');w=Path('/var/tmp/kprog-worktrees/kprog-xhelpertet')
sys.path.insert(0,'/workspaces/.agent-state/kprog-lanes/coordinator/tools')
from vindex import request_context
rows=[l.split('\t') for l in (raw/'remaining.tsv').read_text().splitlines()]
diag={x['request']:x for x in json.loads((raw/'diagnosis.json').read_text())}
results=raw/'remaining-results';results.mkdir(exist_ok=True)
cmd=['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py']
loader=Path('/workspaces/kprog-raw/verify-separate-20261201/bin/verify-b')
def call(args):
 return subprocess.run(args,capture_output=True,text=True,stdin=subprocess.DEVNULL)
def verify(row):
 post=row[2];key=row[0]+'-'+post;gen=raw/'candidate-gen'/key
 g=json.loads((gen/'gen.json').read_text()); result={'request':post,'generation':g,'candidate_commit':g['source_commit'],'task':'xhelpertet'}
 dest=results/(post+'.json')
 def save():dest.write_text(json.dumps(result,indent=2)+'\n')
 if g['status']!='generated':
  result['status']='generation-error';save();return
 obj=gen/'trusted_x86.bpf.o';old=Path(diag[post]['B'])
 p=call(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py',str(old),str(obj)])
 result['comparison']={'rc':p.returncode,'stdout':p.stdout,'stderr':p.stderr};save()
 if p.returncode not in (0,1):
  result['status']='comparison-error';save();return
 if p.stdout.strip().startswith('same '):
  result.update(status=diag[post]['retained_verdict'],verdict_handling='same-retained',log=diag[post]['log']);save();return
 art=json.loads((gen/'artifacts.json').read_text())
 ctx=results/(post+'-context.json');ctx.write_text(json.dumps(request_context(row,art,hashlib.sha256(loader.read_bytes()).hexdigest(),{}),indent=2)+'\n')
 p=call(cmd+['claim',str(obj),str(ctx),'xhelpertet'])
 result['claim']={'rc':p.returncode,'stdout':p.stdout,'stderr':p.stderr};save()
 if p.returncode==0:
  retained=json.loads(p.stdout);result.update(status=retained['verdict'],verdict_handling='index-retained',log=retained['log']);save();return
 if p.returncode!=1:
  result['status']='claim-deferred' if p.returncode==3 else 'claim-error';save();return
 req=results/(post+'.tsv');req.write_text('\t'.join(row)+'\n')
 result['verify_source_commit']=subprocess.check_output(['git','-C',str(w),'rev-parse','HEAD'],text=True).strip()
 result['verify_source_sha256']={n:hashlib.sha256((w/n).read_bytes()).hexdigest() for n in ('kprog/verify/run_guest.sh','kprog/verify/verify_guest.py')};save()
 env=dict(os.environ,REQ=str(req),CPUS='16-17',VCPUS='2',MEM='4G')
 with (results/(post+'-guest.log')).open('w') as f:
  p=subprocess.run(['bash',str(w/'kprog/verify/run_guest.sh'),'1',str(raw/'candidate-gen'),str(raw/'candidate-verdicts')],env=env,stdout=f,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL)
 result['guest_rc']=p.returncode
 vf=raw/'candidate-verdicts'/(key+'.json')
 if not vf.exists():result['status']='guest-error';save();return
 v=json.loads(vf.read_text());result.update(load=v,status=v['status'],log=str(vf.with_suffix('.log.gz')));save()
 if v['status'] not in ('accepted','refused'):return
 p=call(cmd+['add',str(obj),str(ctx),v['status'],result['log'],'xhelpertet'])
 result['add']={'rc':p.returncode,'stdout':p.stdout,'stderr':p.stderr};save()
 print(post,result['status'],'add_rc='+str(p.returncode),flush=True)
pending={r[2]:r for r in rows if not (results/(r[2]+'.json')).exists()}
while pending:
 ready=[p for p,r in pending.items() if (raw/'candidate-gen'/(r[0]+'-'+p)/'gen.json').exists()]
 for post in ready:verify(pending.pop(post))
 if pending:
  try:os.kill(3856744,0)
  except ProcessLookupError:
   for post in pending:(results/(post+'.json')).write_text(json.dumps({'request':post,'status':'generation-ended-without-result'})+'\n')
   break
  time.sleep(15)
