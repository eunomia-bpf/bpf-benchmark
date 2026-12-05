#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-atetframe16
(ulimit -v 6291456; export ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin; taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/atetframe5/requests.tsv /workspaces/kprog-raw/atetframe16/gen /var/tmp/kprog-tmp/atetframe16/gen 2)
echo $? > /workspaces/kprog-raw/atetframe16/generate.rc
