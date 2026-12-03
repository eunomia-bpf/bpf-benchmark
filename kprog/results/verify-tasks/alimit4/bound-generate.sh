#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-alimit2
export ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin
taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/alimit2/zero.tsv /workspaces/kprog-raw/alimit2/gen-bound /var/tmp/kprog-tmp/alimit2-bound 2 < /dev/null
echo $? > /workspaces/kprog-raw/alimit2/bound-generate.rc
