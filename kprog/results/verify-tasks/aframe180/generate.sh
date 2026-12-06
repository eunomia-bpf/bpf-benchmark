#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-aframe180 || exit 1
export ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin PYTHONDONTWRITEBYTECODE=1
(ulimit -v 6291456; exec timeout --signal=TERM --kill-after=15s 6600s taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/aframe180/requests.tsv /workspaces/kprog-raw/aframe180/gen /var/tmp/kprog-tmp/aframe180/build 2)
rc=$?
printf '%s\n' "$rc" > /workspaces/kprog-raw/aframe180/generate.rc
exit "$rc"
