#!/bin/bash
set -eu
R=/workspaces/kprog-raw/xcensus18
PID=$(cat "$R/controller.pid")
while [ -r /proc/$PID/stat ] && [ "$(awk '{print $3}' /proc/$PID/stat)" != Z ]; do sleep 20; done
if [ ! -e "$R/generation.rc" ]; then echo 'Controller stopped while generation remains active; preserve the worktree and reconcile controller.log.'; exit 2; fi
python3 "$R/retain.py" < /dev/null
python3 "$R/report.py" < /dev/null
if python3 -c 'import json,sys; sys.exit(0 if json.load(open("/workspaces/kprog-raw/xcensus18/receipt/audit.json"))["complete"] else 1)' < /dev/null; then
 bash /workspaces/.agent-state/kprog-lanes/coordinator/wt.sh drop xcensus18load > "$R/worktree-cleanup.log" 2>&1
fi
flock "$R/receipt.lock" bash "$R/commit-receipt.sh"
date -u +%FT%TZ > "$R/finalization-end.txt"
