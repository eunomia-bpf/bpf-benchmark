#!/bin/bash
set +e
cd /var/tmp/kprog-worktrees/kprog-arange123
(ulimit -v 6291456; ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin taskset -c 8-19 python3 /workspaces/kprog-raw/arange123/generate.py) > /workspaces/kprog-raw/arange123/generation.log 2>&1 < /dev/null
echo $? > /workspaces/kprog-raw/arange123/generation-exit.txt
python3 /workspaces/kprog-raw/arange123/compare.py > /workspaces/kprog-raw/arange123/comparison.log 2>&1 < /dev/null
echo $? > /workspaces/kprog-raw/arange123/comparison-exit.txt
date -u +%FT%TZ > /workspaces/kprog-raw/arange123/pipeline.done
python3 /workspaces/kprog-raw/arange123/submit.py > /workspaces/kprog-raw/arange123/submission.log 2>&1 < /dev/null
echo $? > /workspaces/kprog-raw/arange123/submission-exit.txt
