#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-atetframe279 || exit 1
(ulimit -v 6291456; export ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin; taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/atetframe279/requests.tsv /workspaces/kprog-raw/atetframe279/gen /var/tmp/kprog-tmp/atetframe279/gen 1) < /dev/null
echo $? > /workspaces/kprog-raw/atetframe279/generate.rc
