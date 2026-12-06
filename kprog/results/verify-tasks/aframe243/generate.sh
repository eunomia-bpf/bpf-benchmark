#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-aframe243 || exit 1
export ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin PYTHONDONTWRITEBYTECODE=1
(ulimit -v 6291456; exec taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/aframe243/requests.tsv /workspaces/kprog-raw/aframe243/gen /var/tmp/kprog-tmp/aframe243/build 1)
rc=$?
printf '%s\n' "$rc" > /workspaces/kprog-raw/aframe243/generate.rc
exit "$rc"
