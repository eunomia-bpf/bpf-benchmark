#!/bin/bash
set -eu
cd /var/tmp/kprog-worktrees/kprog-aframe35
export ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin PYTHONDONTWRITEBYTECODE=1
ulimit -v 16777216
exec taskset -c 8-19 python3 -u kprog/verify/gen.py /workspaces/kprog-raw/aframe32/scalar32.tsv /workspaces/kprog-raw/aframe36/gen-recovered /var/tmp/kprog-tmp/aframe36/recovered 1 < /dev/null
