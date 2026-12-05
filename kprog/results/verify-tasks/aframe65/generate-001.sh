#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-aframe58
ulimit -v 6291456
ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/aframe54/requests.tsv /workspaces/kprog-raw/aframe65/gen-packed-exit /var/tmp/kprog-tmp/aframe65-packed-exit 1 < /dev/null
echo $? > /workspaces/kprog-raw/aframe65/generation-001.rc
