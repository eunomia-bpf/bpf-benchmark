#!/bin/bash
R=/workspaces/kprog-raw/copyhelper30
cd /var/tmp/kprog-worktrees/kprog-copyhelper30
git rev-parse HEAD > "$R/source30-commit.txt"
ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin taskset -c 8-19 python3 kprog/verify/gen.py "$R/requests.tsv" "$R/generated30" /var/tmp/kprog-tmp/copyhelper30/generation30 2 < /dev/null
echo $? > "$R/generate30.rc"
