#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-agenerr149 || exit 1
export ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin
(ulimit -v 6291456; python3 /workspaces/kprog-raw/agenerr149/measure2.py taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/agenerr149/requests.tsv /workspaces/kprog-raw/agenerr149/candidate2 /var/tmp/kprog-tmp/agenerr149/gen2 1) < /dev/null
echo $? > /workspaces/kprog-raw/agenerr149/generate2.done
