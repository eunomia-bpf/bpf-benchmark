from pathlib import Path
import subprocess,time,json,os
r=Path('/workspaces/kprog-raw/agenerr158')
def run(name,*args):
 subprocess.run(['python3',str(r/name),*args],stdin=subprocess.DEVNULL,check=True)
def stage(s):
 (r/'pipeline-state.json').write_text(json.dumps(dict(stage=s,pid=os.getpid(),time=time.time()),indent=2)+'\n')
stage('generation')
while not (r/'generate.done').exists():time.sleep(2)
if (r/'generate.done').read_text().strip()!='0':
 stage('generation-error')
 with (r/'worktree-drop.log').open('w') as output:
  subprocess.run(['bash','/workspaces/.agent-state/kprog-lanes/coordinator/wt.sh','drop','agenerr158'],stdin=subprocess.DEVNULL,stdout=output,stderr=subprocess.STDOUT)
 import signal
 os.kill(int((r/'loadserver.pid').read_text()),signal.SIGTERM)
 raise SystemExit(1)
run('dispatch.py')
with (r/'worktree-drop.log').open('w') as output:
 subprocess.run(['bash','/workspaces/.agent-state/kprog-lanes/coordinator/wt.sh','drop','agenerr158'],stdin=subprocess.DEVNULL,stdout=output,stderr=subprocess.STDOUT,check=True)
stage('first-load')
jobs=json.loads((r/'jobs.json').read_text())
for job in jobs:
 phase=job['phase']
 while not (r/(phase+'-result.tar.gz')).exists():time.sleep(3)
run('driver.py','--collect')
records=json.loads((r/'records.json').read_text())
with (r/'verdict-summary.txt').open('w') as out:
 for item in records.values():
  if 'log' in item:
   subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vlog.py',item['log']],stdin=subprocess.DEVNULL,stdout=out,check=True)
stage('verdicts-recorded')
import signal
server_pid = int((r/'loadserver.pid').read_text())
os.kill(server_pid, signal.SIGTERM)
(r/'loadserver-stopped.json').write_text(json.dumps(dict(pid=server_pid, time=time.time()))+'\n')
