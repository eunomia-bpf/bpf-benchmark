#!/bin/bash
set -u
cd /var/tmp/kprog-worktrees/kprog-arange110
(ulimit -v 6291456; ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin taskset -c 8-19 python3 /workspaces/kprog-raw/arange110/generate.py < /dev/null) > /workspaces/kprog-raw/arange110/generation.log 2>&1
rc=$?
printf '%s\n' "$rc" > /workspaces/kprog-raw/arange110/generation-exit.txt
if [ "$rc" -eq 0 ]; then
 python3 /workspaces/kprog-raw/arange110/compare.py > /workspaces/kprog-raw/arange110/comparison.log 2>&1 < /dev/null
 printf '%s\n' "$?" > /workspaces/kprog-raw/arange110/comparison-exit.txt
fi
date -u +%FT%TZ > /workspaces/kprog-raw/arange110/pipeline.done
if [ -f /workspaces/kprog-raw/arange110/comparison-exit.txt ] && [ "$(cat /workspaces/kprog-raw/arange110/comparison-exit.txt)" = 0 ]; then
 python3 /workspaces/kprog-raw/arange110/submit.py > /workspaces/kprog-raw/arange110/submission.log 2>&1 < /dev/null
 printf '%s\n' "$?" > /workspaces/kprog-raw/arange110/submission-exit.txt
fi
bash /workspaces/.agent-state/kprog-lanes/coordinator/wt.sh drop arange110 > /workspaces/kprog-raw/arange110/worktree-drop.log 2>&1 < /dev/null
printf '%s\n' "$?" > /workspaces/kprog-raw/arange110/worktree-drop-exit.txt
date -u +%FT%TZ > /workspaces/kprog-raw/arange110/worker.done
