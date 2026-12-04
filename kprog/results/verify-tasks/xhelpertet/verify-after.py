import hashlib,json,os,subprocess,sys,time
from pathlib import Path
raw=Path('/workspaces/kprog-raw/xhelpertet'); w=Path('/var/tmp/kprog-worktrees/kprog-xhelpertet')
sys.path.insert(0,'/workspaces/.agent-state/kprog-lanes/coordinator/tools')
from vindex import request_context
row=(raw/'pilot.tsv').read_text().strip('\n').split('\t'); key=row[0]+'-'+row[2]
gen=raw/'candidate-gen'/key; gj=gen/'gen.json'
while not gj.exists():
 try: os.kill(3837406,0)
 except ProcessLookupError: raise SystemExit('Generation ended before gen.json')
 time.sleep(15)
g=json.loads(gj.read_text()); result={'generation':g,'candidate_commit':'3f64313f27','task':'xhelpertet'}
def save(): (raw/'pilot-result.json').write_text(json.dumps(result,indent=2)+'\n')
if g['status']!='generated':
 result['status']='generation-error'; save(); raise SystemExit(1)
old=Path('/workspaces/kprog-raw/verify-fix-small-20261202/vfsmall8/gen')/key/'trusted_x86.bpf.o'
obj=gen/'trusted_x86.bpf.o'; art=json.loads((gen/'artifacts.json').read_text())
p=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py',str(old),str(obj)],capture_output=True,text=True,stdin=subprocess.DEVNULL)
result['comparison']={'rc':p.returncode,'stdout':p.stdout,'stderr':p.stderr}; save()
if p.returncode not in (0,1): raise SystemExit('B comparison failed')
if p.stdout.strip().startswith('same '):
 result.update(status='refused',verdict_handling='same-retained',log='/workspaces/kprog-raw/verify-fix-small-20261202/vfsmall13/current-verdicts/'+key+'.log.gz'); save(); raise SystemExit(0)
loader=Path('/workspaces/kprog-raw/verify-separate-20261201/bin/verify-b')
context=request_context(row,art,hashlib.sha256(loader.read_bytes()).hexdigest(),{})
ctx=raw/'pilot-context.json'; ctx.write_text(json.dumps(context,indent=2)+'\n')
cmd=['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py']
p=subprocess.run(cmd+['claim',str(obj),str(ctx),'xhelpertet'],capture_output=True,text=True,stdin=subprocess.DEVNULL)
result['claim']={'rc':p.returncode,'stdout':p.stdout,'stderr':p.stderr}; save()
if p.returncode==0:
 result.update(status=json.loads(p.stdout)['verdict'],verdict_handling='index-retained'); save(); raise SystemExit(0)
if p.returncode!=1:
 result['status']='claim-deferred' if p.returncode==3 else 'claim-error'; save(); raise SystemExit(p.returncode)
repo=Path('/workspaces/repository')
result['verify_source_commit']=subprocess.check_output(['git','-C',str(repo),'rev-parse','HEAD'],text=True).strip()
result['verify_source_sha256']={n:hashlib.sha256((repo/n).read_bytes()).hexdigest() for n in ('kprog/verify/run_guest.sh','kprog/verify/verify_guest.py')}
save()
env=dict(os.environ,REQ=str(raw/'pilot.tsv'),CPUS='12-13',VCPUS='2',MEM='4G')
with (raw/'pilot-guest.log').open('w') as f:
 p=subprocess.run(['bash',str(w/'kprog/verify/run_guest.sh'),'1',str(raw/'candidate-gen'),str(raw/'candidate-verdicts')],env=env,stdout=f,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL)
result['guest_rc']=p.returncode
verdict=raw/'candidate-verdicts'/(key+'.json')
if not verdict.exists():
 result['status']='guest-error'; save(); raise SystemExit(1)
v=json.loads(verdict.read_text()); result['load']=v; result['status']=v['status']; result['log']=str(verdict.with_suffix('.log.gz')); save()
if v['status'] not in ('accepted','refused'): raise SystemExit(1)
p=subprocess.run(cmd+['add',str(obj),str(ctx),v['status'],result['log'],'xhelpertet'],capture_output=True,text=True,stdin=subprocess.DEVNULL)
result['add']={'rc':p.returncode,'stdout':p.stdout,'stderr':p.stderr}; save()
print(json.dumps({'status':result['status'],'add_rc':p.returncode}),flush=True)
raise SystemExit(p.returncode)
