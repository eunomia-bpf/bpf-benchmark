#!/bin/bash
set -u
r=/workspaces/kprog-raw/atetframe151
w=/var/tmp/kprog-worktrees/kprog-atetframe151
cd "$w" || exit 1
(ulimit -v 6291456; export ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin; taskset -c 8-19 python3 "$r/capture_gen.py") > "$r/generate.log" 2>&1 < /dev/null
rc=$?
echo "$rc" > "$r/generate.rc"
[ "$rc" = 0 ] || exit "$rc"
python3 "$r/prepare-candidate.py" > "$r/prepare.log" 2>&1 < /dev/null
rc=$?
echo "$rc" > "$r/prepare.rc"
[ "$rc" = 0 ] || exit "$rc"
python3 "$r/candidate-frame-evidence.py" > "$r/frame.log" 2>&1 < /dev/null
echo "$?" > "$r/frame.rc"
