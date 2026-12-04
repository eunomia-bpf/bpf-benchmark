#!/bin/bash
R=/workspaces/kprog-raw/copyhelper31
cd /var/tmp/kprog-worktrees/kprog-copyhelper31
git rev-parse HEAD > "$R/source31-commit.txt"
ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin taskset -c 8-19 python3 kprog/verify/gen.py "$R/requests.tsv" "$R/generated31" /var/tmp/kprog-tmp/copyhelper31/generation31-final 2 < /dev/null
echo $? > "$R/generate31.rc"
