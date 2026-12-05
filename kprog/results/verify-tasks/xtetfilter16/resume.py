from pathlib import Path
import json,subprocess,os,datetime
b=Path('/workspaces/kprog-raw/xtetfilter16');p=Path('/workspaces/kprog-raw/xtetfilter15/round-finite');w=Path('/var/tmp/kprog-worktrees/kprog-xtetfilter14');t=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools')
r=json.loads((p/'validation.json').read_text());selected=[x for x in r if x.get('claim_rc')==1];assert len(selected)==1
x=selected[0];out=b/'verdicts-load1';assert not out.exists();out.mkdir()
env=dict(os.environ,REQ=str(p/'load.tsv'),INNER='/workspaces/kprog-raw/xtetfilter11/round-iterator/inner',CPUS='8-13',VCPUS='2',MEM='2G')
(b/'started.json').write_text(json.dumps(dict(time=datetime.datetime.now(datetime.timezone.utc).isoformat(),reservation_task='xtetfilter15',request=x['request'],memory='2G',virtual_memory_limit_kib=6291456),indent=2))
with (b/'guest.log').open('w') as f:
 c=subprocess.run(['bash',str(w/'kprog/verify/run_guest.sh'),'1',str(p/'gen'),str(out)],env=env,stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT)
(b/'guest.exit').write_text(str(c.returncode)+'\n');vp=out/(x['key']+'.json')
if not vp.exists():raise RuntimeError('guest returned no verdict; retain existing reservation')
v=json.loads(vp.read_text());assert v['status'] in ('accepted','refused'),v
c=subprocess.run(['python3',str(t/'vindex.py'),'add',x['object'],x['context'],v['status'],str(out/(x['key']+'.log.gz')),'xtetfilter15'],capture_output=True,text=True,stdin=subprocess.DEVNULL)
(b/'index-add.json').write_text(c.stdout);assert c.returncode==0,c.stderr
for x in r:
 c=subprocess.run(['python3',str(t/'vindex.py'),'lookup',x['object'],x['context']],capture_output=True,text=True,stdin=subprocess.DEVNULL)
 x['lookup_rc']=c.returncode;x['lookup']=json.loads(c.stdout);assert c.returncode==0,(x['request'],c.stdout);x['verdict']=x['lookup']['verdict']
(b/'validation.json').write_text(json.dumps(r,indent=2));(b/'done').write_text('done\n')
print(json.dumps(dict(generated=len(r),actual_loads=1,verdicts={z:sum(x['verdict']==z for x in r) for z in ('accepted','refused')})),flush=True)
