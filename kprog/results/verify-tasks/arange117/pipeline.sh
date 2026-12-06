#!/bin/bash
set -u
cd /var/tmp/kprog-worktrees/kprog-arange117
(ulimit -v 6291456; ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin taskset -c 8-19 python3 /workspaces/kprog-raw/arange117/generate.py < /dev/null) > /workspaces/kprog-raw/arange117/generation.log 2>&1
rc=$?
printf '%s\n' "$rc" > /workspaces/kprog-raw/arange117/generation-exit.txt
if [ "$rc" -eq 0 ]; then
 python3 /workspaces/kprog-raw/arange117/compare.py > /workspaces/kprog-raw/arange117/comparison.log 2>&1 < /dev/null
 printf '%s\n' "$?" > /workspaces/kprog-raw/arange117/comparison-exit.txt
fi
date -u +%FT%TZ > /workspaces/kprog-raw/arange117/pipeline.done
if [ -f /workspaces/kprog-raw/arange117/comparison-exit.txt ] && [ "$(cat /workspaces/kprog-raw/arange117/comparison-exit.txt)" = 0 ]; then
 python3 /workspaces/kprog-raw/arange117/submit.py > /workspaces/kprog-raw/arange117/submission.log 2>&1 < /dev/null
 printf '%s\n' "$?" > /workspaces/kprog-raw/arange117/submission-exit.txt
fi
date -u +%FT%TZ > /workspaces/kprog-raw/arange117/worker.done
