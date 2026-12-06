#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-aframe167 || exit 1
export ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin
(ulimit -v 6291456; timeout --signal=TERM --kill-after=15s 9000s taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/aframe167/requests.tsv /workspaces/kprog-raw/aframe167/gen /var/tmp/kprog-tmp/aframe167/build 3)
rc=$?
printf '%s\n' "$rc" > /workspaces/kprog-raw/aframe167/generate.rc
