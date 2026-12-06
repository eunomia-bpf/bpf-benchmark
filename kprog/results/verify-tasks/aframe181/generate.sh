#!/bin/bash
ulimit -c 0
cd /var/tmp/kprog-worktrees/kprog-aframe181 || exit 1
export ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin
(ulimit -v 6291456; /usr/bin/time -v -o /workspaces/kprog-raw/aframe181/generation.time taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/aframe181/first.tsv /workspaces/kprog-raw/aframe181/gen /var/tmp/kprog-tmp/aframe181/gen 1)
printf '%s\n' "$?" > /workspaces/kprog-raw/aframe181/generation.rc
