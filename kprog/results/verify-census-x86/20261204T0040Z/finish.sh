#!/bin/bash
set -e
R=/workspaces/kprog-raw/xcensus16
python3 "$R/load-new.py" < /dev/null
python3 "$R/report.py" < /dev/null
bash "$R/commit-receipt.sh"
bash /workspaces/.agent-state/kprog-lanes/coordinator/wt.sh drop xcensus16 > "$R/worktree-cleanup.log" 2>&1
