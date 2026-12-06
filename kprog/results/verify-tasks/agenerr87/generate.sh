#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-agenerr87
export ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin
(ulimit -v 6291456; taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/agenerr87/requests.tsv /workspaces/kprog-raw/agenerr87/candidate /var/tmp/kprog-tmp/agenerr87/gen 1) < /dev/null
echo $? > /workspaces/kprog-raw/agenerr87/generate.done
