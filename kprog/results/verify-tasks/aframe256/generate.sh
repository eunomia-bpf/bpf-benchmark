#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-aframe256 || exit 1
export ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin PYTHONDONTWRITEBYTECODE=1
(ulimit -v 6291456; exec taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/aframe256/requests.tsv /workspaces/kprog-raw/aframe256/aframe259-gen /var/tmp/kprog-tmp/aframe256/aframe259-build 1) < /dev/null
rc=$?
printf '%s\n' "$rc" > /workspaces/kprog-raw/aframe256/aframe259-generate.rc
exit "$rc"
