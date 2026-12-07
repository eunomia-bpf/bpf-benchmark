#!/bin/bash
set -eu
export GEN_LOCK_HELD=1
export ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin
export KPROG_FRONTEND_REGION_LOG=/workspaces/kprog-raw/aframe273/region-measurements.jsonl
cd /var/tmp/kprog-worktrees/kprog-aframe273
ulimit -v 6291456
exec python3 /workspaces/kprog-raw/aframe273/measure.py taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/aframe267/requests.tsv /workspaces/kprog-raw/aframe273/generated-current /var/tmp/kprog-tmp/aframe273/generation 1
