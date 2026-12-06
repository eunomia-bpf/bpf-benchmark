#!/bin/bash
set -eu
cd /var/tmp/kprog-worktrees/kprog-arange107
(ulimit -v 6291456; ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin taskset -c 8-19 python3 /workspaces/kprog-raw/arange107/generate.py < /dev/null) > /workspaces/kprog-raw/arange107/generation.log 2>&1
printf '0\n' > /workspaces/kprog-raw/arange107/generation-exit.txt
python3 /workspaces/kprog-raw/arange107/compare.py > /workspaces/kprog-raw/arange107/comparison.log 2>&1 < /dev/null
printf '0\n' > /workspaces/kprog-raw/arange107/comparison-exit.txt
date -u +%FT%TZ > /workspaces/kprog-raw/arange107/pipeline.done
python3 /workspaces/kprog-raw/arange107/submit.py > /workspaces/kprog-raw/arange107/submission.log 2>&1 < /dev/null
printf '0\n' > /workspaces/kprog-raw/arange107/submission-exit.txt
