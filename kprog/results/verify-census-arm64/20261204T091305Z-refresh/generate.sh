#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-acensus24
export ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin PYTHONDONTWRITEBYTECODE=1
ulimit -v 6291456
taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/acensus24/requests.tsv /workspaces/kprog-raw/acensus24/gen /var/tmp/kprog-tmp/acensus24 4 < /dev/null
printf '%s\n' "$?" > /workspaces/kprog-raw/acensus24/generate.rc
