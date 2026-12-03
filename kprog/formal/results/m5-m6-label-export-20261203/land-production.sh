#!/bin/bash
set -e
R=/workspaces/kprog-raw/formal71
cd /var/tmp/kprog-worktrees/kprog-formal71
[ "$(cat "$R/before.exit")" = 0 ]
[ "$(cat "$R/after.exit")" = 0 ]
python3 - <<'PY'
import subprocess, json
from pathlib import Path
r=Path('/workspaces/kprog-raw/formal71'); results=[]
for line in (r/'requests.tsv').read_text().splitlines():
 row=line.split('\t'); key=row[0]+'-'+row[2]
 p=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py',str(r/'before'/key/'trusted_arm64.bpf.o'),str(r/'after'/key/'trusted_arm64.bpf.o')],capture_output=True,text=True)
 results.append(dict(app=row[1],post=row[2],entry=row[3],key=key,exit=p.returncode,comparison=p.stdout.strip(),stderr=p.stderr.strip()))
 print(row[1],row[2],p.returncode,p.stdout.strip(),flush=True)
(r/'bsame.json').write_text(json.dumps(results,indent=2)+'\n')
assert len(results)==20 and all(x['exit']==0 and x['comparison'].startswith('same') for x in results)
PY
git status --short --branch
git diff --check
git add -- kprog/arm64/arm64_sim_local_bpf.h
git diff --cached --stat
[ "$(git diff --cached --name-only)" = kprog/arm64/arm64_sim_local_bpf.h ]
git commit -m 'Give ordinary arm64 conditional branches unique fallthrough labels' -m 'Follows kprog/docs/design.md: specialize the faithful interpreter to P and compile the resulting C into B. The two ordinary-C branch expansions retain their conditions and jumps with distinct function-scoped labels. All 20 arm64 sample B objects retain identical verifier-visible contents.'
git rev-parse HEAD > "$R/production-commit.txt"
bash /workspaces/.agent-state/kprog-lanes/coordinator/wt.sh land formal71
echo 0 > "$R/land.exit"
