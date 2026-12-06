from pathlib import Path
import subprocess,os,json,datetime,hashlib,gzip,re,shutil,sys,select
r=Path('/workspaces/kprog-raw/xlsframe78');w=Path('/var/tmp/kprog-worktrees/kprog-xlsframe78');shared=Path('/workspaces/repository');tool=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools');task='xlsframe78';key='x86_kvm_corpus_20261201_143829_608812-post-LSEu4v';gen=r/'gen';b=gen/key/'trusted_x86.bpf.o';candidate='52f2606a21'
def run(args,name,**kw):
 with (r/(name+'.log')).open('w') as log:
  p=subprocess.Popen([str(a) for a in args],cwd=w if w.exists() else shared,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,**kw);(r/(name+'.pid')).write_text(str(p.pid)+'\n');rc=p.wait()
 (r/(name+'.exit')).write_text(str(rc)+'\n');return rc
def record(status):
 (r/'pipeline-status.json').write_text(json.dumps(dict(status=status,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()),indent=2)+'\n');print(status,flush=True)
record('generation running')
pid=int((r/'generate.pid').read_text())
try:
 fd=os.pidfd_open(pid);select.select([fd],[],[]);os.close(fd)
except ProcessLookupError:pass
status='generation failed';verdict=None;processed=None;insn=None;frames=None;landed=False;reason='';source=candidate
try:
 if not (r/'generate.exit').exists() or (r/'generate.exit').read_text().strip()!='0' or not b.exists():raise RuntimeError('generation incomplete; inspect generate.log')
 gd=json.loads((gen/key/'gen.json').read_text());source=gd.get('source_commit',candidate)
 if gd.get('status')!='generated':raise RuntimeError('generation status '+str(gd.get('status')))
 run(['python3','/workspaces/kprog-raw/xlsframe59/frames.py',b],'frames');frames=json.loads((r/'frames.log').read_text())
 old=Path('/workspaces/kprog-raw/xlsframe77/gen')/key/'trusted_x86.bpf.o'
 if run(['python3',tool/'bsame.py',old,b],'bsame'):raise RuntimeError('comparison error')
 if (r/'bsame.log').read_text().startswith('same'):
  verdict='refused';status='same B; retained refusal; no load'
 else:
  ctx=r/'context.json';d=json.loads(Path('/workspaces/kprog-raw/xlsframe36/fix/context.json').read_text());d['verify_b_sha256']=hashlib.sha256(Path('/workspaces/kprog-raw/verify-separate-20261201/bin/verify-b').read_bytes()).hexdigest();ctx.write_text(json.dumps(d,indent=2)+'\n')
  identity=dict(worktree_source=source,shared_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=shared,text=True).strip(),files={})
  for n in ['run_guest.sh','verify_guest.py','inner_shapes.py']:
   local=w/'kprog/verify'/n;remote=shared/'kprog/verify'/n
   identity['files'][n]=dict(worktree=hashlib.sha256(local.read_bytes()).hexdigest(),shared=hashlib.sha256(remote.read_bytes()).hexdigest())
  (r/'verification-source-identity.json').write_text(json.dumps(identity,indent=2)+'\n')
  rc=run(['python3',tool/'vindex.py','claim',b,ctx,task],'claim')
  if rc==0:
   status='retained verdict; no load'
   data=json.loads((r/'claim.log').read_text());verdict=data.get('verdict') or data.get('status')
  elif rc==3:status='busy claim; no load'
  elif rc!=1:raise RuntimeError('claim error')
  else:
   record('loading changed B once')
   env=os.environ.copy();env.update(REQ='/workspaces/kprog-raw/xlsframe72/requests.tsv',INNER='/workspaces/kprog-raw/xlsframe5/inner',CPUS='8-11')
   run(['bash',w/'kprog/verify/run_guest.sh','1',gen,r/'verdicts'],'load',env=env)
   jp=r/'verdicts'/(key+'.json')
   if not jp.exists():raise RuntimeError('load produced no verdict; claim retained')
   verdict=json.loads(jp.read_text()).get('status')
   if verdict not in ['accepted','refused']:raise RuntimeError('unexpected verdict '+str(verdict))
   log=r/'verdicts'/(key+'.log.gz')
   if run(['python3',tool/'vindex.py','add',b,ctx,verdict,log,task],'index-add'):raise RuntimeError('index add error')
   run(['python3',tool/'vindex.py','lookup',b,ctx],'lookup')
   run(['python3',tool/'vlog.py',log],'summary')
   text=gzip.open(log,'rt',errors='replace').read()
   m=re.search(r'processed (\d+) insns',text);processed=int(m[1]) if m else None
   lines=text.splitlines();end=max([i for i,l in enumerate(lines) if l.startswith('verification time')] or [len(lines)])
   for line in reversed(lines[:end]):
    m=re.match(r'^(\d+): \(',line)
    if m:insn=int(m[1]);break
   status='changed B '+verdict+'; one load; indexed'
 if verdict=='accepted':
  if run(['bash','/workspaces/.agent-state/kprog-lanes/coordinator/wt.sh','land',task],'land'):raise RuntimeError('accepted candidate; landing needs continuation')
  landed=True
 else:
  if run(['bash','/workspaces/.agent-state/kprog-lanes/coordinator/wt.sh','drop',task],'drop'):raise RuntimeError('worktree save/drop needs continuation')
except Exception as e:
 reason=str(e);status+='; '+reason
record(status)
nextstep=('Continue the coordinator census on landed source.' if landed else 'Read frames.log and summary.log; inspect the first refusal with its source mapping. If the chain exceeds 512 bytes, measure the remaining full-width scalar components and local proof coverage before further lowering. Otherwise map the first refused instruction to P. Restore the saved 52f2606a21 candidate in the next task worktree; keep the indexed verdict and load only a different B once.')
result=f'''Candidate {source}: Propagate numeric proofs through machine predecessors, arithmetic and initialized full-width spill reloads; retain full-width discriminator snapshots.
Tracee post-LSEu4v: before 0 accepted / 1 refused; after {1 if verdict=='accepted' and landed else 0} accepted / {0 if verdict=='accepted' and landed else 1} refused (named cohort; census owns application totals).
{status}.
Frame: {json.dumps(frames)}.
First refusal instruction: {insn if verdict=='refused' else 'none'}; processed: {processed}.
Value checks: 40960 numeric/arithmetic executions, 8192 CFG-edge executions, 10240 spill-proof executions, 10240 discriminator executions and 3072 mixed-width executions passed; six call-clobber checks passed.
Production landed: {landed}. Raw evidence: {r}.
Exact next step: {nextstep}
Blocker: {reason or ('none' if landed else 'candidate has no landed acceptance gain')}.
No background generation or load remains in this pipeline.
'''
(r/'result.md').write_text(result);Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/xlsframe78/result.md').write_text(result)
o=shared/'kprog/results/verify-tasks'/task;o.mkdir(parents=True,exist_ok=True)
(r/'README.md').write_text('# xlsframe78: numeric spill proof closure\n\n'+result)
for p in [r/'README.md',r/'result.md',*[r/n for n in ['check_arithmetic.py','check_cfg.py','check_cfg_edges.py','check_spill_proofs.py','check-cfg.log','check-cfg-edges.log','check-spill-proofs.log','check_discriminator.py','check_discriminator.log','check_mixed.py','check_mixed.log','measure.py','measure_arithmetic.py','measure_cfg.py','measure_spills.py','remaining-coverage.json','arithmetic-coverage.json','cfg-coverage.json','spill-coverage.json','entry-instruction-evidence.json','previous-summary.txt','previous-frames.json']],r/'measured-cause.json',r/'finish.py',r/'pipeline-status.json',*sorted(r.glob('*.exit')),*[r/n for n in ['frames.log','bsame.log','claim.log','context.json','index-add.log','lookup.log','summary.log','verification-source-identity.json','land.log','drop.log']]]:
 if p.exists():shutil.copyfile(p,o/p.name)
if (gen/key/'gen.json').exists():shutil.copyfile(gen/key/'gen.json',o/'gen.json')
if (r/'verdicts').exists():
 for p in (r/'verdicts').iterdir():
  if p.is_file():shutil.copyfile(p,o/p.name)
(r/'receipt-message.txt').write_text('Record numeric spill proof closure and checker outcome\n')
paths=[str(p.relative_to(shared)) for p in sorted(o.iterdir())]
run(['bash','/workspaces/.agent-state/kprog-lanes/coordinator/csub/commit.sh',task,r/'receipt-message.txt',*paths],'receipt-commit')
