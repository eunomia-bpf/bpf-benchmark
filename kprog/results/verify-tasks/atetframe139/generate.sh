#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-atetframe139 || exit 2
(ulimit -v 6291456; export ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin; taskset -c 8-19 python3 /workspaces/kprog-raw/atetframe139/capture_gen.py < /dev/null)
rc=$?
echo "$rc" > /workspaces/kprog-raw/atetframe139/generate.rc
exit "$rc"
