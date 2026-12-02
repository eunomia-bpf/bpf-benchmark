#!/bin/bash
set -euo pipefail
cd /workspaces/repository
D=kprog/results/verify-fix-20261202/vfscalar24
R=/workspaces/kprog-raw/verify-fix-scalar24-20261202
trap 'echo $? > "$R/continuation-exit-code.txt"; date -u > "$R/continuation-ended.txt"' EXIT
while [ "$(cat "$R/phase")" != complete ]; do
 if [ -f "$R/exit-code.txt" ]; then echo census-ended-before-completion > "$R/continuation-phase"; exit 1; fi
 sleep 30
done
echo census-receipt > "$R/continuation-phase"
python3 "$D/receipt.py" < /dev/null
mapfile -d '' receipts < <(git ls-files -z --cached --others --exclude-standard -- "$D/census")
printf 'Record current x86 per-program stock-verifier census\n' > "$R/message-census.txt"
/workspaces/.agent-state/kprog-lanes/coordinator/csub/commit.sh vfscalar24 "$R/message-census.txt" "${receipts[@]}"
if python3 - <<'PY'
from pathlib import Path
import csv
p=Path('kprog/results/verify-fix-20261202/vfscalar24/census/programs.tsv')
rows=list(csv.DictReader(p.open(),delimiter='\t'))
raise SystemExit(0 if any(x['entry']=='perf_go_labels' and x['status']!='accepted' for x in rows) else 1)
PY
then
 echo helper-length > "$R/continuation-phase"
 bash "$D/window.sh" helper-length < /dev/null > "$R/helper-length.log" 2>&1
fi
if python3 - <<'PY'
from pathlib import Path
import csv
rows=list(csv.DictReader(Path('kprog/results/verify-fix-20261202/vfscalar24/census/programs.tsv').open(),delimiter='\t'))
raise SystemExit(0 if any(x['entry']=='event_execve' and x['status']=='generation-error' for x in rows) else 1)
PY
then
 echo event-frame > "$R/continuation-phase"
 bash "$D/window.sh" event-frame < /dev/null > "$R/event-frame.log" 2>&1
fi
echo completed-prepared-candidates > "$R/continuation-phase"
