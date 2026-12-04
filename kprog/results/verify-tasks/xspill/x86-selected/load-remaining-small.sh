#!/bin/bash
set -eu
R=/workspaces/kprog-raw/xspill
W=/var/tmp/kprog-worktrees/kprog-xspill
while [ ! -f "$R/remaining-small-selection.done" ]; do sleep 5; done
python3 "$R/prepare-load.py" x86 "$R/selected-x86" remaining-small < /dev/null
cp "$R/load-plan-x86.json" "$R/remaining-small-load-plan.json"
python3 - <<'PY'
from pathlib import Path
import json,hashlib,subprocess
r=Path('/workspaces/kprog-raw/xspill');w=Path('/var/tmp/kprog-worktrees/kprog-xspill')
x=dict(source_commit=subprocess.check_output(['git','-C',str(w),'rev-parse','HEAD'],stdin=subprocess.DEVNULL,text=True).strip(),verify_commit=subprocess.check_output(['git','-C',str(w),'log','-1','--format=%H','--','kprog/verify'],stdin=subprocess.DEVNULL,text=True).strip(),files={n:hashlib.sha256((w/n).read_bytes()).hexdigest() for n in ['kprog/verify/run_guest.sh','kprog/verify/verify_guest.py','kprog/verify/inner_shapes.py']})
(r/'remaining-small-verify-identity.json').write_text(json.dumps(x,indent=2)+'\n')
PY
if [ -s "$R/load-x86.tsv" ]; then
 REQ="$R/load-x86.tsv" INNER="$R/verdicts-x86-remaining-small/inner" MEM=3G VCPUS=1 CPUS=8-19 bash "$W/kprog/verify/run_guest.sh" 1 "$R/load-gen-x86" "$R/verdicts-x86-remaining-small" > "$R/remaining-small-guest.log" 2>&1 < /dev/null
fi
python3 - <<'PY'
from pathlib import Path
import json,subprocess,gzip,re,collections
r=Path('/workspaces/kprog-raw/xspill');records=json.loads((r/'remaining-small-load-plan.json').read_text());logs=[];excerpts=[]
for x in records:
 if x['mode']=='first-load':
  log=r/'verdicts-x86-remaining-small'/(x['key']+'.log.gz');z=json.loads(log.with_suffix('').with_suffix('.json').read_text());assert z['status'] in ['accepted','refused'],z
  q=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py','add',x['object'],x['context'],z['status'],str(log),'xspill2'],capture_output=True,text=True,stdin=subprocess.DEVNULL,check=True)
  x.update(status=z['status'],log=str(log),index_add=q.stdout.strip())
 if 'log' not in x:continue
 q=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vlog.py',x['log']],capture_output=True,text=True,stdin=subprocess.DEVNULL,check=True);logs.append(q.stdout.strip());print(q.stdout,flush=True)
 m=re.search(r'\tB(\d+)\t',q.stdout)
 if not m:continue
 ring=collections.deque(maxlen=12);keep=[];found=False;left=0
 with gzip.open(x['log'],'rt',errors='replace') as f:
  for l in f:
   if not found and re.match(r'\s*'+m[1]+r':',l):keep.extend(ring);found=True;left=14
   if left:keep.append(l);left-=1
   if found and not left:break
   ring.append(l)
 excerpts.append(x['post']+'\n'+''.join(keep))
(r/'remaining-small-verdicts.json').write_text(json.dumps(records,indent=2)+'\n');(r/'remaining-small-vlog.tsv').write_text('\n'.join(logs)+'\n');(r/'remaining-small-refusal-excerpts.txt').write_text('\n'.join(excerpts))
PY
echo done > "$R/remaining-small-load.done"
