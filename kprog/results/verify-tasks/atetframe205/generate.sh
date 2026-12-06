#!/bin/bash
r=/workspaces/kprog-raw/atetframe205
cd /var/tmp/kprog-worktrees/kprog-atetframe205 || exit 1
(ulimit -v 6291456; export ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin; taskset -c 8-19 python3 "$r/capture_gen.py") > "$r/generate.log" 2>&1 < /dev/null
rc=$?
echo "$rc" > "$r/generate.rc"
exit "$rc"
