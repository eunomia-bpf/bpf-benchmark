from pathlib import Path
import json,subprocess,time,traceback,signal,os,re,gzip
R=Path('/workspaces/kprog-raw/agenerr137');C=Path('/workspaces/.agent-state/kprog-lanes/coordinator');deadline=time.monotonic()+1500
(R/'pipeline-start.txt').write_text(str(time.time())+'\n')
def waitfile(p):
 while not p.exists() and time.monotonic()<deadline:time.sleep(5)
 if not p.exists():raise TimeoutError(str(p))
def run(n,*args):subprocess.run(['python3',str(R/n),*args],stdin=subprocess.DEVNULL,check=True)
try:
 waitfile(R/'generate.done');assert (R/'generate.done').read_text().strip()=='0'
 run('dispatch.py')
 for job in json.loads((R/'jobs.json').read_text()):waitfile(R/(job['phase']+'-result.tar.gz'))
 run('driver.py','--collect')
 run('summarize_visits.py')
 records=json.loads((R/'records.json').read_text());summary=[]
 with (R/'candidate-vlog.txt').open('w') as f:
  for k,x in records.items():
   summary.append({n:x.get(n) for n in ['request','source_commit','verify_commit','status','comparison','claim_rc','log']})
   if x.get('log'):subprocess.run(['python3',str(C/'tools/vlog.py'),x['log']],stdin=subprocess.DEVNULL,stdout=f,check=True)
 (R/'verdict-summary.json').write_text(json.dumps(summary,indent=2)+'\n')
 if any(x['status'] in ('claim-busy','claimed-for-first-load','load-error') for x in records.values()):raise RuntimeError('Pending or pre-checker outcome; inspect retained claim without loading again')
 if any(x['status']=='accepted' for x in records.values()):
  with (R/'landing.log').open('w') as f:p=subprocess.run(['bash',str(C/'wt.sh'),'land','agenerr137'],stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT)
  assert p.returncode==0,'landing log requires inspection'
  (R/'landing.done').write_text(subprocess.check_output(['git','-C','/workspaces/repository','rev-parse','HEAD'],stdin=subprocess.DEVNULL).decode())
 else:
  if any(x['status']=='refused' and x.get('mode')=='one-changed-B-load' for x in records.values()):
   run('reconstruct_current.py');run('map_current.py')
   m=json.load(gzip.open(R/'B-mapping.json.gz','rt'));v=(R/'candidate-vlog.txt').read_text();hit=re.search(r'\tB(\d+)\t',v)
   if hit:
    at=int(hit[1]);last=None
    for i in range(at+1):
     if m['mapping'][str(i)].get('P'):last=m['mapping'][str(i)]['P']
    e=dict(source_commit=m['source_commit'],B_sha256=m['B_sha256'],first_refusal=m['mapping'][str(at)],preceding_P=last,summary=v.strip());(R/'current-instruction-evidence.json').write_text(json.dumps(e,indent=2)+'\n')
  with (R/'worktree-drop.log').open('w') as f:p=subprocess.run(['bash',str(C/'wt.sh'),'drop','agenerr137'],stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT)
  assert p.returncode==0,'worktree cleanup requires inspection'
  (R/'worktree.done').write_text('Candidate saved and worktree removed; no named acceptance gained\n')
 (R/'pipeline.done').write_text('generation, comparison and first-verdict step completed\n')
except Exception:(R/'pipeline.error').write_text(traceback.format_exc())
finally:
 if (R/'pipeline.done').exists():
  pid=int((R/'loadserver.pid').read_text());p=Path(f'/proc/{pid}/cmdline')
  if p.exists() and str(R/'loadserver.py').encode() in p.read_bytes():os.kill(pid,signal.SIGTERM)
 run('report.py')
