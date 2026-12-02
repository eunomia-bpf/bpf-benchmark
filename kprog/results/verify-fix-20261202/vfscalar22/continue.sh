#!/bin/bash
set -euo pipefail
cd /workspaces/repository
D=kprog/results/verify-fix-20261202/vfscalar22
O=/workspaces/kprog-raw/verify-fix-scalar22-20261202
P=/workspaces/kprog-raw/verify-fix-scalar21-20261202
mkdir -p "$O"
trap 'echo $? > "$O/exit-code.txt"; date -u > "$O/ended.txt"' EXIT
echo waiting-for-census > "$O/phase"
while [ "$(cat "$P/phase" 2>/dev/null)" != complete ]; do
 if ! kill -0 269712 2>/dev/null; then
  echo predecessor-ended-before-completion > "$O/phase"
  exit 1
 fi
 sleep 30
done
python3 "$D/receipt.py" baseline < /dev/null > "$O/baseline-summary.log"
mapfile -d '' receipts < <(git ls-files -z --cached --others --exclude-standard -- "$D/baseline")
printf 'Record the complete scalar-push regression program list\n' > "$O/message-baseline.txt"
git status --short --branch -uno -- "$D"
/workspaces/.agent-state/kprog-lanes/coordinator/csub/commit.sh vfscalar22 "$O/message-baseline.txt" "${receipts[@]}"
echo helper-length-window > "$O/phase"
bash "$D/helper-length-window.sh" < /dev/null > "$O/helper-length.log" 2>&1
echo complete > "$O/phase"
