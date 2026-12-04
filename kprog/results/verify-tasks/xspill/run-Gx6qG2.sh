#!/bin/bash
set -e
python3 - <<'PY'
from pathlib import Path
import os,signal,time,json
r=Path('/workspaces/kprog-raw/xspill');root=int((r/'probe-extra.pid').read_text())
while True:
 p=r/'post-Gx6qG2-extra-options.json'
 if p.exists() and len(json.loads(p.read_text()))==3:break
 time.sleep(2)
while True:
 candidates=[]
 for p in Path('/proc').iterdir():
  if not p.name.isdigit():continue
  try:
   cmd=(p/'cmdline').read_bytes().replace(b'\0',b' ').decode()
   parent=int((p/'stat').read_text().split(') ')[1].split()[1])
  except (OSError,ValueError,IndexError):continue
  if parent==root and '/var/tmp/kprog-tmp/xspill/probe/' in cmd:candidates.append(int(p.name))
 if len(candidates)==1:
  os.kill(candidates[0],signal.SIGSTOP);(r/'paused-for-Gx6qG2.pid').write_text(str(candidates[0])+'\n');break
 time.sleep(1)
PY
held=$(cat /workspaces/kprog-raw/xspill/paused-for-Gx6qG2.pid)
trap 'kill -CONT "$held" 2>/dev/null || true' EXIT
taskset -c 8-19 python3 /workspaces/kprog-raw/xspill/compile-Gx6qG2.py < /dev/null
python3 /workspaces/kprog-raw/xspill/prepare-load.py x86 /workspaces/kprog-raw/xspill/selected-x86 selected < /dev/null
if [ -s /workspaces/kprog-raw/xspill/load-x86.tsv ]; then
 REQ=/workspaces/kprog-raw/xspill/load-x86.tsv INNER=/workspaces/kprog-raw/xspill/verdicts-x86-selected/inner MEM=3G VCPUS=1 CPUS=8-19 bash /var/tmp/kprog-worktrees/kprog-xspill/kprog/verify/run_guest.sh 1 /workspaces/kprog-raw/xspill/load-gen-x86 /workspaces/kprog-raw/xspill/verdicts-x86-selected > /workspaces/kprog-raw/xspill/Gx6qG2-guest.log 2>&1 < /dev/null
fi
python3 - <<'PY'
from pathlib import Path
import json,subprocess
r=Path('/workspaces/kprog-raw/xspill');record=next(x for x in json.loads((r/'load-plan-x86.json').read_text()) if x['post']=='post-Gx6qG2')
if record['mode']=='first-load':
 result=json.loads((r/'verdicts-x86-selected'/(record['key']+'.json')).read_text());log=r/'verdicts-x86-selected'/(record['key']+'.log.gz')
 assert result['status'] in ['accepted','refused'],result
 q=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py','add',record['object'],record['context'],result['status'],str(log),'xspill'],capture_output=True,text=True,stdin=subprocess.DEVNULL,check=True)
 record.update(status=result['status'],log=str(log),index_add=q.stdout.strip())
(r/'Gx6qG2-verdict.json').write_text(json.dumps(record,indent=2)+'\n')
q=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vlog.py',record['log']],capture_output=True,text=True,stdin=subprocess.DEVNULL,check=True)
(r/'Gx6qG2-vlog.tsv').write_text(q.stdout);print(q.stdout,flush=True)
PY
echo complete > /workspaces/kprog-raw/xspill/Gx6qG2.done
