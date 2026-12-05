#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-abdframe1
ulimit -v 6291456
export ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin
exec taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/abdframe1/requests.tsv /workspaces/kprog-raw/abdframe1/gen /var/tmp/kprog-tmp/abdframe1/build 1
