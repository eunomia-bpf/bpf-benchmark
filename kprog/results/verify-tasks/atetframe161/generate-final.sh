#!/bin/bash
set -eu
cd /var/tmp/kprog-worktrees/kprog-atetframe161
source /workspaces/kprog-raw/atetframe103/target.env
set +e
(ulimit -v 6291456; export ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin; taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/atetframe161/requests.tsv /workspaces/kprog-raw/atetframe161/candidate-gen /var/tmp/kprog-tmp/atetframe161/candidate-gen 1 < /dev/null)
rc=$?
printf '%s\n' "$rc" > /workspaces/kprog-raw/atetframe161/final-generate.rc
exit "$rc"
