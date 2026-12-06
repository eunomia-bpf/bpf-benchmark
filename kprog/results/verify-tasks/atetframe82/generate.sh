#!/bin/bash
set -u
R=/workspaces/kprog-raw/atetframe82
trap 'status=$?; echo "$status" > "$R/generate.rc"' EXIT
cd /var/tmp/kprog-worktrees/kprog-atetframe80 || exit 1
(ulimit -v 6291456; ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin taskset -c 8-10 python3 kprog/verify/gen.py "$R/requests.tsv" "$R/gen" /var/tmp/kprog-tmp/atetframe82/gen 1 < /dev/null)
