#!/bin/bash
R=/workspaces/kprog-raw/copyhelper32
cd /var/tmp/kprog-worktrees/kprog-copyhelper32
git rev-parse HEAD > "$R/source32-commit.txt"
ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin taskset -c 8-19 python3 kprog/verify/gen.py "$R/requests.tsv" "$R/generated32" /var/tmp/kprog-tmp/copyhelper32/generation31-final 2 < /dev/null
echo $? > "$R/generate32.rc"
