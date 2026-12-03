#!/bin/bash
R=/workspaces/kprog-raw/atrlimit21
cd /var/tmp/kprog-worktrees/kprog-atrlimit21
ulimit -v unlimited
ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin taskset -c 8-19 python3 kprog/verify/gen.py "$R/requests.tsv" "$R/gen" /var/tmp/kprog-tmp/atrlimit21 1 < /dev/null
rc=$?
echo "$rc" > "$R/generate.rc"
exit "$rc"
