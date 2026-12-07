#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-atetframe360 || exit 2
(ulimit -v 6291456; export ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin; taskset -c 8-19 python3 /workspaces/kprog-raw/atetframe360/generate-keep.py < /dev/null)
printf '%s\n' "$?" > /workspaces/kprog-raw/atetframe360/generate.rc
