from pathlib import Path
import subprocess,json,datetime,sys,os,shutil,hashlib
r=Path('/workspaces/kprog-raw/xlsframe69');w=Path('/var/tmp/kprog-worktrees/kprog-xlsframe69');key='x86_kvm_corpus_20261201_143829_608812-post-LSEu4v';b=r/'related.bpf.o';tool=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools')
def run(args,name,**kw):
 with (r/(name+'.log')).open('w') as log:
  p=subprocess.Popen([str(a) for a in args],cwd=w,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,**kw);(r/(name+'.pid')).write_text(str(p.pid)+'\n');rc=p.wait()
 (r/(name+'.exit')).write_text(str(rc)+'\n');return rc
def status(s):
 (r/'load-status.json').write_text(json.dumps(dict(status=s,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()),indent=2)+'\n');print(s,flush=True)
for name in ['verify_guest.py','run_guest.sh']:
 if (w/'kprog/verify'/name).read_bytes() != (Path('/workspaces/repository/kprog/verify')/name).read_bytes():status('verification source mismatch');sys.exit(2)
(r/'verify-commit.txt').write_text(subprocess.check_output(['git','rev-parse','HEAD'],cwd=w,text=True))
base=Path('/workspaces/kprog-raw/xlsframe59/gen')/key
dst=r/'gen'/key;dst.mkdir(parents=True,exist_ok=True)
for name in ['gen.json','artifacts.json']:
 shutil.copyfile(base/name,dst/name)

if not (dst/'trusted_x86.bpf.o').is_symlink(): (dst/'trusted_x86.bpf.o').symlink_to(b)
art=json.loads((dst/'artifacts.json').read_text());art['simulator_object']=str(b);(dst/'artifacts.json').write_text(json.dumps(art,indent=2)+'\n')
meta=json.loads((dst/'gen.json').read_text());meta['candidate_transform']='paired-store exact-low32 private-tag reload at bb.32216; retained-MIR diagnostic';meta['candidate_provenance']=json.loads((r/'source-provenance.json').read_text());(dst/'gen.json').write_text(json.dumps(meta,indent=2)+'\n')
shutil.copyfile('/workspaces/kprog-raw/xlsframe59/requests.tsv',r/'requests.tsv')
old=Path('/workspaces/kprog-raw/xlsframe67/fixedframe/fixedframe.bpf.o')
rc=run(['python3',tool/'bsame.py',old,b],'bsame')
if rc:status('comparison error');sys.exit(2)
if (r/'bsame.log').read_text().startswith('same'):status('same: retain latest verdict');sys.exit(0)
rc=run(['python3',tool/'bsame.py',Path('/workspaces/kprog-raw/xlsframe43/packed-tags/LSEu4v.map-ext.bpf.o'),b],'bsame-xlsframe43')
if rc:status('xlsframe43 comparison error');sys.exit(2)
if (r/'bsame-xlsframe43.log').read_text().startswith('same'):status('same xlsframe43; retain verdict');sys.exit(0)
ctx=r/'context.json';d=json.loads(Path('/workspaces/kprog-raw/xlsframe36/fix/context.json').read_text());d['verify_b_sha256']=hashlib.sha256(Path('/workspaces/kprog-raw/verify-separate-20261201/bin/verify-b').read_bytes()).hexdigest();ctx.write_text(json.dumps(d,indent=2)+'\n')
rc=run(['python3',tool/'vindex.py','claim',b,ctx,'xlsframe69'],'claim')
if rc==0:status('retained verdict; no load');sys.exit(0)
if rc==3:status('busy claim; no load');sys.exit(0)
if rc!=1:status('claim error');sys.exit(2)
# Use this task's original request row.
env=os.environ.copy();env.update(REQ=str(r/'requests.tsv'),INNER='/workspaces/kprog-raw/xlsframe5/inner',CPUS='8-11')
status('loading changed experiment once')
rc=run(['bash',w/'kprog/verify/run_guest.sh','1',r/'gen',r/'verdicts'],'load',env=env)
p=r/'verdicts'/(key+'.json')
if not p.exists():status('load produced no verdict; claim retained');sys.exit(2)
verdict=json.loads(p.read_text()).get('status')
if verdict not in ['accepted','refused']:status('unexpected verdict '+str(verdict));sys.exit(2)
rc=run(['python3',tool/'vindex.py','add',b,ctx,verdict,r/'verdicts'/(key+'.log.gz'),'xlsframe69'],'index-add')
status('verdict '+verdict+'; index add exit '+str(rc))
