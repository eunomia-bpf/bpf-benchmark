#!/bin/bash
R=/workspaces/kprog-raw/copyhelper29
cd /var/tmp/kprog-worktrees/kprog-copyhelper29
git rev-parse HEAD > "$R/source29-commit.txt"
ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin taskset -c 8-19 python3 kprog/verify/gen.py "$R/requests.tsv" "$R/generated29" /var/tmp/kprog-tmp/copyhelper29/generation29 2 < /dev/null
echo $? > "$R/generate29.rc"
