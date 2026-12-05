#!/bin/bash
set -u
cd /var/tmp/kprog-worktrees/kprog-arange82
(ulimit -v 6291456; ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin taskset -c 8-19 python3 /workspaces/kprog-raw/arange82/generate.py) > /workspaces/kprog-raw/arange82/generation.log 2>&1
rc=$?
echo "$rc" > /workspaces/kprog-raw/arange82/generation-exit.txt
if [ "$rc" -eq 0 ]; then
 python3 /workspaces/kprog-raw/arange82/compare.py > /workspaces/kprog-raw/arange82/comparison.log 2>&1
 echo "$?" > /workspaces/kprog-raw/arange82/comparison-exit.txt
fi
if [ "$rc" -eq 0 ] && [ "$(cat /workspaces/kprog-raw/arange82/comparison-exit.txt)" -eq 0 ]; then
 date -u +%FT%TZ > /workspaces/kprog-raw/arange82/pipeline.done
 python3 /workspaces/kprog-raw/arange82/submit.py > /workspaces/kprog-raw/arange82/submission.log 2>&1
 echo "$?" > /workspaces/kprog-raw/arange82/submission-exit.txt
fi
date -u +%FT%TZ > /workspaces/kprog-raw/arange82/pipeline.done
