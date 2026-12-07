import os,json,subprocess,sys
from pathlib import Path
R=Path('/workspaces/kprog-raw/copyhelper231');P=Path('/workspaces/kprog-raw/copyhelper229');W=Path('/var/tmp/kprog-worktrees/kprog-copyhelper231');T=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools')
key='x86_kvm_corpus_20261201_164031_677736-post-fg2gAp'
art=json.loads((P/'gen-v2'/key/'artifacts.json').read_text());b=Path(art['simulator_object']);context=P/'loads'/(key+'.context.json')
lookup=subprocess.run(['python3',str(T/'vindex.py'),'lookup',str(b),str(context)],capture_output=True,text=True,stdin=subprocess.DEVNULL);(R/'preload-lookup.json').write_text(lookup.stdout+lookup.stderr)
if lookup.returncode not in (0,1):sys.exit(lookup.returncode)
if json.loads(lookup.stdout).get('match'):
 (R/'result-load.json').write_text(json.dumps({'status':'retained','record':json.loads(lookup.stdout)}));sys.exit(0)
out=R/'verdicts';out.mkdir(exist_ok=True)
req=R/'request.tsv';req.write_text((P/'loads/load-requests-post-fg2gAp.tsv').read_text())
env=dict(os.environ,REQ=str(req),INNER=str(P/'loads/inner'),CPUS='8-11',VCPUS='4',MEM='16G',PATH=str(R/'bin')+':'+os.environ['PATH'])
with (R/'guest.log').open('w') as log:
 p=subprocess.run(['bash',str(W/'kprog/verify/run_guest.sh'),'1',str(P/'gen-v2'),str(out)],cwd='/workspaces/repository',env=env,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
(R/'guest.exit').write_text(str(p.returncode)+'\n')
f=out/(key+'.json')
if not f.exists():
 (R/'result-load.json').write_text(json.dumps({'status':'no-verdict','guest_exit':p.returncode}));sys.exit(2)
rec=json.loads(f.read_text());log=out/(key+'.log.gz')
if rec.get('status') in ('accepted','refused'):
 add=subprocess.run(['python3',str(T/'vindex.py'),'add',str(b),str(context),rec['status'],str(log),'copyhelper229'],capture_output=True,text=True,stdin=subprocess.DEVNULL);(R/'index-add.txt').write_text(add.stdout+add.stderr);rec['index_add_exit']=add.returncode
 with (R/'vlog.txt').open('w') as outlog:subprocess.run(['python3',str(T/'vlog.py'),str(log)],stdin=subprocess.DEVNULL,stdout=outlog,stderr=subprocess.STDOUT)
(R/'result-load.json').write_text(json.dumps(rec,indent=2)+'\n')
