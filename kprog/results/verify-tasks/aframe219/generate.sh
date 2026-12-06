#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-aframe219 || exit 1
export ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin PYTHONDONTWRITEBYTECODE=1
(ulimit -v 6291456; exec timeout 1200s taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/aframe198/requests.tsv /workspaces/kprog-raw/aframe219/candidate-gen /var/tmp/kprog-tmp/aframe219 1) < /dev/null
printf '%s\n' "$?" > /workspaces/kprog-raw/aframe219/generation.rc
