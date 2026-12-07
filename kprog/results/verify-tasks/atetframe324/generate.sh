#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-atetframe324 || exit 2
(ulimit -v 6291456; export ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin; taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/atetframe324/requests.tsv /workspaces/kprog-raw/atetframe324/gen /var/tmp/kprog-tmp/atetframe324/gen 1 < /dev/null)
rc=$?
printf '%s\n' "$rc" > /workspaces/kprog-raw/atetframe324/generate.rc
