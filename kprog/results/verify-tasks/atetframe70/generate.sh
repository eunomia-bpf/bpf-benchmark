#!/bin/bash
set -e
cd /var/tmp/kprog-worktrees/kprog-atetframe70
R=/workspaces/kprog-raw/atetframe70
S=/var/tmp/kprog-tmp/atetframe70
mkdir -p "$S"
set +e
(ulimit -v 6291456; export ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin; taskset -c 8-13 python3 kprog/verify/gen.py "$R/requests.tsv" "$R/gen" "$S/gen" 1 < /dev/null)
rc=$?
echo "$rc" > "$R/generate.rc"
exit "$rc"
