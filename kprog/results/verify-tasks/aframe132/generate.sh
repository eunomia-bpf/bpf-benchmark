#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-aframe132 || exit 1
(ulimit -v 6291456; ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/aframe54/requests.tsv /workspaces/kprog-raw/aframe132/gen-specialized /var/tmp/kprog-tmp/aframe132-specialized 1 < /dev/null)
rc=$?
echo "$rc" > /workspaces/kprog-raw/aframe132/generation.rc
