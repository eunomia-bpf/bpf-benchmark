#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-atetframe237 || exit 1
(ulimit -v 6291456; export ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin; taskset -c 8-19 python3 /workspaces/kprog-raw/atetframe237/capture_gen.py) > /workspaces/kprog-raw/atetframe237/generate.log 2>&1 < /dev/null
echo $? > /workspaces/kprog-raw/atetframe237/generate.rc
