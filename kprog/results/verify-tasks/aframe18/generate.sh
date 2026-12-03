#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-aframe18
export ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin PYTHONDONTWRITEBYTECODE=1
ulimit -v 16777216
taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/aframe18/requests.tsv /workspaces/kprog-raw/aframe18/gen /var/tmp/kprog-tmp/aframe18 1 < /dev/null
rc=$?
echo "$rc" > /workspaces/kprog-raw/aframe18/generation.rc
exit "$rc"
