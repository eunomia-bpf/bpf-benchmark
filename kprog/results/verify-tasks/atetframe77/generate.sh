#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-atetframe75
(ulimit -v 6291456; ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin taskset -c 8-10 python3 /workspaces/kprog-raw/atetframe77/generate-preserve.py < /dev/null)
echo $? > /workspaces/kprog-raw/atetframe77/generate.rc
