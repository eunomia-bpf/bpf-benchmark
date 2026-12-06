#!/bin/bash
set -u
R=/workspaces/kprog-raw/arange132
while [ ! -f "$R/generation-exit.txt" ]; do sleep 5; done
if [ "$(cat "$R/generation-exit.txt")" = 0 ]; then
 python3 "$R/compare.py" > "$R/comparison.log" 2>&1 < /dev/null
 echo $? > "$R/comparison-exit.txt"
 if [ "$(cat "$R/comparison-exit.txt")" = 0 ]; then
  echo complete > "$R/pipeline.done"
  python3 "$R/submit.py" > "$R/submission.log" 2>&1 < /dev/null
  echo $? > "$R/submission-exit.txt"
 fi
fi
bash /workspaces/.agent-state/kprog-lanes/coordinator/wt.sh drop arange132 > "$R/worktree-drop.log" 2>&1 < /dev/null
echo $? > "$R/worktree-drop-exit.txt"
echo complete > "$R/followthrough.done"
