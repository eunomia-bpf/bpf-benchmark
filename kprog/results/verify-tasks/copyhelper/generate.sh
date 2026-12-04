#!/bin/bash
set -u
ulimit -v 6291456
cd /var/tmp/kprog-worktrees/kprog-copyhelper
ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/copyhelper/pilot.tsv /workspaces/kprog-raw/copyhelper/gen /var/tmp/kprog-tmp/copyhelper 3 < /dev/null
printf '%s\n' "$?" > /workspaces/kprog-raw/copyhelper/generate.rc
