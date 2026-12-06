#!/bin/bash
ulimit -c 0
cd /var/tmp/kprog-worktrees/kprog-aframe210 || exit 1
export ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin CLANG=/var/tmp/kprog-tmp/aframe210/bin/clang-phase
export PATH=/var/tmp/kprog-tmp/aframe210/bin:$PATH
(ulimit -v 6291456; taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/aframe207/first.tsv /workspaces/kprog-raw/aframe210/gen /var/tmp/kprog-tmp/aframe210/gen 1)
printf '%s\n' "$?" > /workspaces/kprog-raw/aframe210/generation.rc
