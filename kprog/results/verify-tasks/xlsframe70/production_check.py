from pathlib import Path
import subprocess,json,datetime,sys,os,shutil,hashlib
r=Path('/workspaces/kprog-raw/xlsframe70');w=Path('/var/tmp/kprog-worktrees/kprog-xlsframe70');key='x86_kvm_corpus_20261201_143829_608812-post-LSEu4v';b=r/'paired.bpf.o';tool=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools')
def run(args,name,**kw):
 with (r/('production-'+name+'.log')).open('w') as log:
  p=subprocess.Popen([str(a) for a in args],cwd=w,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,**kw);(r/('production-'+name+'.pid')).write_text(str(p.pid)+'\n');rc=p.wait()
 (r/('production-'+name+'.exit')).write_text(str(rc)+'\n');return rc
def status(s):
 (r/'production-load-status.json').write_text(json.dumps(dict(status=s,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()),indent=2)+'\n');print(s,flush=True)
(r/'production-verify-commit.txt').write_text(subprocess.check_output(['git','rev-parse','HEAD'],cwd=w,text=True))
dst=r/'production-gen'/key
b=dst/'trusted_x86.bpf.o'
old=r/'paired.bpf.o'
rc=run(['python3',tool/'bsame.py',old,b],'bsame')
if rc:status('comparison error');sys.exit(2)
if (r/'production-bsame.log').read_text().startswith('same'):status('same: retain latest verdict');sys.exit(0)
rc=run(['python3',tool/'bsame.py',Path('/workspaces/kprog-raw/xlsframe43/packed-tags/LSEu4v.map-ext.bpf.o'),b],'bsame-xlsframe43')
if rc:status('xlsframe43 comparison error');sys.exit(2)
if (r/'production-bsame-xlsframe43.log').read_text().startswith('same'):status('same xlsframe43; retain verdict');sys.exit(0)
ctx=r/'production-context.json';d=json.loads(Path('/workspaces/kprog-raw/xlsframe36/fix/context.json').read_text());d['verify_b_sha256']=hashlib.sha256(Path('/workspaces/kprog-raw/verify-separate-20261201/bin/verify-b').read_bytes()).hexdigest();ctx.write_text(json.dumps(d,indent=2)+'\n')
rc=run(['python3',tool/'vindex.py','claim',b,ctx,'xlsframe71'],'claim')
if rc==0:status('retained verdict; no load');sys.exit(0)
if rc==3:status('busy claim; no load');sys.exit(0)
if rc!=1:status('claim error');sys.exit(2)
# Use this task's original request row.
env=os.environ.copy();env.update(REQ=str(r/'requests.tsv'),INNER='/workspaces/kprog-raw/xlsframe5/inner',CPUS='8-11')
status('loading changed experiment once')
rc=run(['bash',w/'kprog/verify/run_guest.sh','1',r/'production-gen',r/'production-verdicts'],'load',env=env)
p=r/'production-verdicts'/(key+'.json')
if not p.exists():status('load produced no verdict; claim retained');sys.exit(2)
verdict=json.loads(p.read_text()).get('status')
if verdict not in ['accepted','refused']:status('unexpected verdict '+str(verdict));sys.exit(2)
rc=run(['python3',tool/'vindex.py','add',b,ctx,verdict,r/'production-verdicts'/(key+'.log.gz'),'xlsframe71'],'index-add')
status('verdict '+verdict+'; index add exit '+str(rc))
