#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-atetframe265 || exit 1
(ulimit -v 6291456; export ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin; taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/atetframe265/requests.tsv /workspaces/kprog-raw/atetframe265/gen /var/tmp/kprog-tmp/atetframe265/gen 1) < /dev/null
echo $? > /workspaces/kprog-raw/atetframe265/generate.rc
