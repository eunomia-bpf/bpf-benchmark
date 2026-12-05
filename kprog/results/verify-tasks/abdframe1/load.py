#!/usr/bin/env python3
import hashlib,json,os,subprocess,sys
from pathlib import Path
D=Path('/workspaces/kprog-raw/abdframe1'); W=Path('/var/tmp/kprog-worktrees/kprog-abdframe1'); T=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools')
sys.path.insert(0,str(T)); from vindex import request_context
row=(D/'requests.tsv').read_text().rstrip('\n').split('\t'); key=row[0]+'-'+row[2]; g=D/'gen'/key
rec=json.loads((g/'gen.json').read_text()); assert rec['status']=='generated',rec
B=g/'trusted_arm64.bpf.o'; old=Path('/workspaces/kprog-raw/acensus2/gen')/key/'trusted_arm64.bpf.o'
p=subprocess.run(['python3',str(T/'bsame.py'),str(old),str(B)],capture_output=True,text=True)
(D/'comparison.txt').write_text(p.stdout+p.stderr); print('comparison',p.stdout.strip(),flush=True)
assert p.returncode in (0,1),p.stderr
subprocess.run(['python3',str(W/'kprog/verify/inner_shapes.py'),str(D/'requests.tsv'),str(D/'inner')],check=True,stdin=subprocess.DEVNULL)
shapes=json.loads((D/'inner'/(key+'.json')).read_text()) if (D/'inner'/(key+'.json')).exists() else {}
binary=Path('/workspaces/kprog-raw/verify-arm64-20261202/bin/verify-b')
context=request_context(row,json.loads((g/'artifacts.json').read_text()),hashlib.sha256(binary.read_bytes()).hexdigest(),shapes)
assert not any(m['name']=='LINUX_KERNEL_VERSION' for m in context['maps'])
cp=D/'context.json'; cp.write_text(json.dumps(context,indent=2)+'\n')
q=subprocess.run(['python3',str(T/'vindex.py'),'claim',str(B),str(cp),'abdframe1'],capture_output=True,text=True)
(D/'claim.json').write_text(q.stdout+q.stderr); print('claim exit',q.returncode,flush=True)
if q.returncode==0:
 v=json.loads(q.stdout); (D/'outcome.json').write_text(json.dumps(dict(status=v['verdict'],source='retained-index',record=v))+'\n'); sys.exit(0)
if q.returncode!=1: sys.exit(q.returncode)
env=dict(os.environ,REQ=str(D/'requests.tsv'),INNER=str(D/'inner'),VERIFY_B=str(binary),CPUS='8-11',VCPUS='4',MEM='4G')
(D/'verify-commit.txt').write_text(subprocess.check_output(['git','-C',str(W),'rev-parse','HEAD']).decode())
with (D/'guest.log').open('w') as f:
 p=subprocess.Popen(['sh',str(W/'kprog/verify/run_guest_arm64.sh'),'1',str(D/'gen'),str(D/'load1')],env=env,stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT)
 (D/'guest.pid').write_text(str(p.pid)+'\n'); rc=p.wait()
result=json.loads((D/'load1'/(key+'.json')).read_text()); result['guest_rc']=rc
(D/'outcome.json').write_text(json.dumps(result,indent=2)+'\n')
print('status',result['status'],flush=True)
if result['status'] in ('accepted','refused'):
 log=D/'load1'/(key+'.log.gz')
 subprocess.run(['python3',str(T/'vindex.py'),'add',str(B),str(cp),result['status'],str(log),'abdframe1'],check=True)
 subprocess.run(['python3',str(T/'vlog.py'),str(log)],check=True)
