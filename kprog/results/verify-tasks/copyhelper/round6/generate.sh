#!/bin/bash
ulimit -v 6291456
cd /var/tmp/kprog-worktrees/kprog-copyhelper6
R=/workspaces/kprog-raw/copyhelper/round6
ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin taskset -c 8-19 python3 kprog/verify/gen.py "$R/requests.tsv" "$R/gen" /var/tmp/kprog-tmp/copyhelper6-gen 3 < /dev/null
echo $? > "$R/generate.rc"
