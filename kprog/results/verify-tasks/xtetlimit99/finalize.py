import json,subprocess,shutil
from pathlib import Path
R=Path('/workspaces/kprog-raw/xtetlimit99')
p=R/'load-results-all.json'
if not p.exists():
 (R/'finalization.json').write_text(json.dumps({'action':'continuation-required','reason':'load driver did not finish'})+'\n')
else:
 results=json.loads(p.read_text())
 action='land' if any(x['status']=='accepted' for x in results) else 'drop'
 with (R/('worktree-'+action+'.log')).open('w') as log:
  run=subprocess.run(['bash','/workspaces/.agent-state/kprog-lanes/coordinator/wt.sh',action,'xtetlimit99'],cwd='/workspaces/repository',stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
 (R/'finalization.json').write_text(json.dumps({'action':action,'exit':run.returncode,'results':results},indent=2)+'\n')
 if run.returncode==0:shutil.rmtree('/var/tmp/kprog-tmp/xtetlimit99',ignore_errors=True)
subprocess.run(['python3',str(R/'snapshot.py'),'complete'],stdin=subprocess.DEVNULL,check=True)
