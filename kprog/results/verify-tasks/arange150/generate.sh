#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-arange150 || exit 2
(ulimit -v 6291456; export ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin; taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/arange150/requests.tsv /workspaces/kprog-raw/arange150/gen /var/tmp/kprog-tmp/arange150 3) > /workspaces/kprog-raw/arange150/generation.log 2>&1 < /dev/null
rc=$?
echo "$rc" > /workspaces/kprog-raw/arange150/generation-exit.txt
