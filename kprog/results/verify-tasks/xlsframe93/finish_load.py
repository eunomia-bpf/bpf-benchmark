from pathlib import Path
import subprocess,os,json,hashlib
R=Path('/workspaces/kprog-raw/xlsframe93');W=Path('/var/tmp/kprog-worktrees/kprog-xlsframe93');M=Path('/workspaces/repository');T=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools')
key='x86_kvm_corpus_20261201_143829_608812-post-LSEu4v';B=Path('/workspaces/kprog-raw/xlsframe92/gen')/key/'trusted_x86.bpf.o'
identity={'candidate':'06793ca298','driver_commit':subprocess.check_output(['git','-C',str(M),'rev-parse','HEAD'],stdin=subprocess.DEVNULL,text=True).strip(),'files':{}}
for p in [W/'kprog/verify/run_guest.sh',M/'kprog/verify/verify_guest.py',W/'kprog/verify/inner_shapes.py']:
 identity['files'][str(p)]=hashlib.sha256(p.read_bytes()).hexdigest()
(R/'verification-source-identity.json').write_text(json.dumps(identity,indent=2)+'\n')
env=os.environ.copy();env.update(REQ='/workspaces/kprog-raw/xlsframe72/requests.tsv',INNER='/workspaces/kprog-raw/xlsframe5/inner',CPUS='8-11')
with (R/'load.log').open('w') as out:
 rc=subprocess.call(['bash',str(W/'kprog/verify/run_guest.sh'),'1','/workspaces/kprog-raw/xlsframe92/gen',str(R/'verdicts')],env=env,stdin=subprocess.DEVNULL,stdout=out,stderr=subprocess.STDOUT)
(R/'load.exit').write_text(str(rc)+'\n')
f=R/'verdicts'/(key+'.json')
if f.exists():
 v=json.loads(f.read_text())['status']; log=R/'verdicts'/(key+'.log.gz')
 if v in ['accepted','refused']:
  with (R/'index-add.log').open('w') as out:
   rc=subprocess.call(['python3',str(T/'vindex.py'),'add',str(B),str(R/'context.json'),v,str(log),'xlsframe93'],stdin=subprocess.DEVNULL,stdout=out,stderr=subprocess.STDOUT)
  (R/'index-add.exit').write_text(str(rc)+'\n')
  with (R/'summary.log').open('w') as out:
   subprocess.call(['python3',str(T/'vlog.py'),str(log)],stdin=subprocess.DEVNULL,stdout=out,stderr=subprocess.STDOUT)
