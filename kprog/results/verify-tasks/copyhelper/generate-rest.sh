#!/bin/bash
ulimit -v 6291456
cd /var/tmp/kprog-worktrees/kprog-copyhelper
ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/copyhelper/arm64-requests.tsv /workspaces/kprog-raw/copyhelper/gen /var/tmp/kprog-tmp/copyhelper 2 < /dev/null
printf '%s\n' "$?" > /workspaces/kprog-raw/copyhelper/generate-arm64.rc
