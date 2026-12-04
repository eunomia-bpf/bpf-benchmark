#!/bin/bash
set -eu
R=/workspaces/kprog-raw/xcensus19
cd /workspaces/repository
[ -e "$R/controller-end.txt" ] || { echo "controller still active; poll recorded PIDs"; exit 3; }
python3 "$R/report.py" < /dev/null
python3 - <<'PY'
from pathlib import Path
import json
R=Path('/workspaces/kprog-raw/xcensus19')
rows=[x.split('\t') for x in (R/'requests.tsv').read_text().splitlines()]
ds={json.loads(p.read_text())['post']:json.loads(p.read_text()) for p in (R/'decisions').glob('*.json')}
assert len(rows)==105
unresolved={r[2]:ds.get(r[2],{}).get('status','missing') for r in rows if ds.get(r[2],{}).get('status') not in ('accepted','refused','generation-error')}
assert not unresolved,unresolved
PY
if [ -d /var/tmp/kprog-worktrees/kprog-xcensus19 ]; then
 bash /workspaces/.agent-state/kprog-lanes/coordinator/wt.sh drop xcensus19 > "$R/worktree-cleanup.log" 2>&1
fi
python3 "$R/publish.py" < /dev/null
printf '%s\n' 'Complete pinned-source x86 census refresh' > "$R/final-message.txt"
mapfile -t receipt_paths < <(python3 - <<'PYFILES'
from pathlib import Path
for p in sorted(Path('kprog/results/verify-census-x86/20261204T0749Z-refresh').iterdir()):
 if p.is_file():print(p)
PYFILES
)
/workspaces/.agent-state/kprog-lanes/coordinator/csub/commit.sh xcensus19 "$R/final-message.txt" "${receipt_paths[@]}" > "$R/final-commit.log" 2>&1
cat "$R/final-commit.log" | tail -2
