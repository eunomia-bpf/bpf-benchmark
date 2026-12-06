#!/bin/bash
set -u
R=/workspaces/kprog-raw/arange141
while [ ! -f "$R/generation-exit.txt" ]; do sleep 3; done
cleanup() {
 bash /workspaces/.agent-state/kprog-lanes/coordinator/wt.sh drop arange141 > "$R/worktree-drop.log" 2>&1 < /dev/null
 echo $? > "$R/worktree-drop-exit.txt"
}
trap cleanup EXIT
[ "$(cat "$R/generation-exit.txt")" = 0 ] || exit 2
python3 "$R/compare.py" > "$R/comparison.log" 2>&1 < /dev/null
rc=$?
echo "$rc" > "$R/comparison-exit.txt"
[ "$rc" = 0 ] || exit "$rc"
echo complete > "$R/pipeline.done"
python3 "$R/submit.py" > "$R/submission.log" 2>&1 < /dev/null
echo $? > "$R/submission-exit.txt"
