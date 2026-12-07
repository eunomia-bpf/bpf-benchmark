from pathlib import Path
import json,os,signal,subprocess,time,traceback
R=Path('/workspaces/kprog-raw/agenerr130');C=Path('/workspaces/.agent-state/kprog-lanes/coordinator');deadline=time.monotonic()+1800
def waitfile(p):
 while not p.exists() and time.monotonic()<deadline:time.sleep(5)
 if not p.exists():raise TimeoutError(str(p))
def run(script,*args):subprocess.run(['python3',str(R/script),*args],stdin=subprocess.DEVNULL,check=True)
try:
 waitfile(R/'generate.done')
 assert (R/'generate.done').read_text().strip()=='0','generation process exit requires inspection'
 run('dispatch.py')
 jobs=json.loads((R/'jobs.json').read_text())
 for job in jobs:waitfile(R/(job['phase']+'-result.tar.gz'))
 if jobs:run('driver.py','--collect')
 rec=json.loads((R/'records.json').read_text());summary=[]
 with (R/'candidate-vlog.txt').open('w') as f:
  for key,x in rec.items():
   summary.append(dict(request=key,status=x['status'],source_commit=x['source_commit'],verify_commit=x['verify_commit'],comparison=x.get('comparison'),claim_rc=x.get('claim_rc'),log=x.get('log')))
   if x.get('log'):subprocess.run(['python3',str(C/'tools/vlog.py'),x['log']],stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT,check=True)
 (R/'verdict-summary.json').write_text(json.dumps(summary,indent=2)+'\n')
 if any(x['status']=='accepted' for x in rec.values()):
  with (R/'landing.log').open('w') as f:p=subprocess.run(['bash',str(C/'wt.sh'),'land','agenerr130'],stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT)
  assert p.returncode==0,'landing requires inspection of landing.log'
  (R/'landing.done').write_text('named request gained; see landing.log\n')
 elif any(x['status'] in ['claim-busy','claimed-for-first-load','load-error'] for x in rec.values()):
  raise RuntimeError('claim or pre-checker outcome remains; inspect records.json without another claim or duplicate load')
 else:
  with (R/'worktree-drop.log').open('w') as f:p=subprocess.run(['bash',str(C/'wt.sh'),'drop','agenerr130'],stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT)
  assert p.returncode==0,'worktree cleanup requires inspection'
  (R/'worktree.done').write_text('saved and dropped; candidate did not add a named acceptance\n')
 (R/'pipeline.done').write_text('generation, comparison and any first load completed; see verdict-summary.json\n')
except Exception:(R/'pipeline.error').write_text(traceback.format_exc())
finally:
 pid=int((R/'loadserver.pid').read_text());p=Path(f'/proc/{pid}/cmdline')
 if (R/'pipeline.done').exists() and p.exists() and str(R/'loadserver.py').encode() in p.read_bytes():os.kill(pid,signal.SIGTERM)
 run('report.py')
 msg=R/'pipeline-message.txt';msg.write_text('Record tag-selector candidate generation and first-verdict outcome\n')
 paths=[str(p.relative_to('/workspaces/repository')) for p in sorted(Path('/workspaces/repository/kprog/results/verify-tasks/agenerr130').iterdir()) if p.is_file()]
 with (R/'pipeline-commit.log').open('w') as f:p=subprocess.run(['bash',str(C/'csub/commit.sh'),'agenerr130-pipeline',str(msg),*paths],stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT)
 (R/'pipeline-commit.done').write_text(str(p.returncode)+'\n')
