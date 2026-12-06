#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-aframe190 || exit 1
export ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin PYTHONDONTWRITEBYTECODE=1
(ulimit -v 6291456; exec taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/aframe190/requests.tsv /workspaces/kprog-raw/aframe190/gen /var/tmp/kprog-tmp/aframe190/build 1)
rc=$?
printf '%s\n' "$rc" > /workspaces/kprog-raw/aframe190/generate.rc
exit "$rc"
