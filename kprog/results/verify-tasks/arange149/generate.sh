#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-arange149 || exit 2
(ulimit -v 6291456; export ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin; taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/arange149/requests.tsv /workspaces/kprog-raw/arange149/gen /var/tmp/kprog-tmp/arange149 3) > /workspaces/kprog-raw/arange149/generation.log 2>&1 < /dev/null
rc=$?
echo "$rc" > /workspaces/kprog-raw/arange149/generation-exit.txt
