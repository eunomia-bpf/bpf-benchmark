#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-atrlimit14
ulimit -v 16777216
ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin PYTHONDONTWRITEBYTECODE=1 taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/atrlimit14/requests.tsv /workspaces/kprog-raw/atrlimit14/gen /var/tmp/kprog-tmp/atrlimit14 1 < /dev/null
rc=$?
echo "$rc" > /workspaces/kprog-raw/atrlimit14/generate.rc
exit "$rc"
