#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-aframe163 || exit 1
export ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin
(ulimit -v 6291456; timeout --signal=TERM --kill-after=15s 7200s taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/aframe163/requests.tsv /workspaces/kprog-raw/aframe163/gen /var/tmp/kprog-tmp/aframe163/build 2)
rc=$?
printf '%s\n' "$rc" > /workspaces/kprog-raw/aframe163/generate.rc
