#!/bin/bash
set -e
W=/var/tmp/kprog-worktrees/kprog-atetframe43
R=/workspaces/kprog-raw/atetframe43
S=/var/tmp/kprog-tmp/atetframe43
mkdir -p "$S" "$R/mir"
cd "$W"
set +e
(ulimit -v 6291456; export ARCH=arm64 CLANG=/workspaces/kprog-raw/atetframe43/capture-clang.py KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin; taskset -c 8-19 python3 kprog/verify/gen.py "$R/requests.tsv" "$R/packed/gen" "$S/packed" 2 < /dev/null)
rc=$?
echo "$rc" > "$R/generation.rc"
[ "$rc" = 0 ] || exit "$rc"
set -e

set -e
(ulimit -v 6291456; taskset -c 8-19 python3 "$R/prepare_ext.py" < /dev/null)
(ulimit -v 6291456; taskset -c 8-19 python3 "$R/map_ext.py" < /dev/null)
printf "0\n" > "$R/candidate.rc"
