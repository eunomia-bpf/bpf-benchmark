from pathlib import Path
import subprocess,time,json,os,signal,traceback
r=Path('/workspaces/kprog-raw/agenerr160');w=Path('/var/tmp/kprog-worktrees/kprog-agenerr160');ctl='/workspaces/.agent-state/kprog-lanes/coordinator/wt.sh'
def run(name,*args):subprocess.run(['python3',str(r/name),*args],stdin=subprocess.DEVNULL,check=True)
def stage(s):
 (r/'pipeline-state.json').write_text(json.dumps(dict(stage=s,pid=os.getpid(),time=time.time()))+'\n')
try:
 stage('generation')
 while not (r/'generate.done').exists():time.sleep(2)
 if (r/'generate.done').read_text().strip()!='0':
  stage('generation-error');raise RuntimeError('generation failed')
 run('dispatch.py');stage('first-load')
 jobs=json.loads((r/'jobs.json').read_text())
 for job in jobs:
  while not (r/(job['phase']+'-result.tar.gz')).exists():time.sleep(3)
 run('driver.py','--collect')
 records=json.loads((r/'records.json').read_text())
 with (r/'verdict-summary.txt').open('w') as out:
  for item in records.values():
   if 'log' in item:subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vlog.py',item['log']],stdin=subprocess.DEVNULL,stdout=out,check=True)
 stage('verdicts-recorded')
 action='land' if all(x['status']=='accepted' for x in records.values()) else 'drop'
 with (r/'worktree-'+action+'.log').open('w') as out:subprocess.run(['bash',ctl,action,'agenerr160'],stdin=subprocess.DEVNULL,stdout=out,stderr=subprocess.STDOUT,check=True)
 stage('landed' if action=='land' else 'saved-and-dropped')
 pid=int((r/'loadserver.pid').read_text());os.kill(pid,signal.SIGTERM)
 (r/'loadserver-stopped.json').write_text(json.dumps(dict(pid=pid,time=time.time()))+'\n')
 run('finalize.py')
except Exception:
 with (r/'pipeline-error.txt').open('w') as f:traceback.print_exc(file=f)
 stage('pipeline-error');raise
