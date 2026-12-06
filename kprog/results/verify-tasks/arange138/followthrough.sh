#!/bin/bash
set -u
R=/workspaces/kprog-raw/arange138
while [ ! -f "$R/generation-exit.txt" ]; do sleep 5; done
if [ "$(cat "$R/generation-exit.txt")" = 0 ]; then
 cd /var/tmp/kprog-worktrees/kprog-arange138 || exit 2
 # Refresh requests whose generator identity changed after the register check.
 # Current-identity objects are reused by gen.py without another generation.
 (ulimit -v 6291456; export ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin; taskset -c 8-19 python3 kprog/verify/gen.py "$R/requests.tsv" "$R/gen" /var/tmp/kprog-tmp/arange138 3) > "$R/final-generation.log" 2>&1 < /dev/null
 rc=$?
 echo "$rc" > "$R/final-generation-exit.txt"
 if [ "$rc" = 0 ]; then
  python3 "$R/compare.py" > "$R/comparison.log" 2>&1 < /dev/null
  rc=$?
  echo "$rc" > "$R/comparison-exit.txt"
  if [ "$rc" = 0 ]; then
   echo complete > "$R/pipeline.done"
   python3 "$R/submit.py" > "$R/submission.log" 2>&1 < /dev/null
   echo $? > "$R/submission-exit.txt"
  fi
 fi
fi
bash /workspaces/.agent-state/kprog-lanes/coordinator/wt.sh drop arange138 > "$R/worktree-drop.log" 2>&1 < /dev/null
echo $? > "$R/worktree-drop-exit.txt"
echo complete > "$R/followthrough.done"
