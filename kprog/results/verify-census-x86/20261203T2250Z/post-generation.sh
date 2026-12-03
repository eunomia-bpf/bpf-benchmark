#!/bin/bash
set -u
R=/workspaces/kprog-raw/xcensus14
P=$(cat "$R/generation.pid")
while [ -r /proc/$P/stat ] && [ "$(awk '{print $3}' /proc/$P/stat)" != Z ]; do sleep 20; done
python3 "$R/load-new.py" < /dev/null
rc=$?
echo "$rc" > "$R/post-generation.rc"
python3 "$R/report.py" < /dev/null
report_rc=$?
if [ "$rc" -eq 0 ] && [ "$report_rc" -eq 0 ]; then
  bash "$R/commit-receipt.sh" > "$R/completion-commit.log" 2>&1
  commit_rc=$?
  echo "$commit_rc" > "$R/completion-commit.rc"
  if [ "$commit_rc" -eq 0 ]; then
    bash /workspaces/.agent-state/kprog-lanes/coordinator/wt.sh drop xcensus14 > "$R/worktree-cleanup.log" 2>&1
  fi
fi
