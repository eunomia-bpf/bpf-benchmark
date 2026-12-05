#!/bin/bash
set -u
cd /var/tmp/kprog-worktrees/kprog-arange73
(ulimit -v 6291456; ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin taskset -c 8-19 python3 /workspaces/kprog-raw/arange73/generate.py) > /workspaces/kprog-raw/arange73/generation.log 2>&1
rc=$?
echo "$rc" > /workspaces/kprog-raw/arange73/generation-exit.txt
if [ "$rc" -eq 0 ]; then
 python3 /workspaces/kprog-raw/arange73/compare.py > /workspaces/kprog-raw/arange73/comparison.log 2>&1
 echo "$?" > /workspaces/kprog-raw/arange73/comparison-exit.txt
fi
date -u +%FT%TZ > /workspaces/kprog-raw/arange73/pipeline.done
