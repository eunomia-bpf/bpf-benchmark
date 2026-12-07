#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-agenerr160 || exit 1
export ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin CLANG=/workspaces/kprog-raw/agenerr160/capture-clang.py
(ulimit -v 6291456; python3 /workspaces/kprog-raw/agenerr160/measure.py taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/agenerr160/requests.tsv /workspaces/kprog-raw/agenerr160/candidate /var/tmp/kprog-tmp/agenerr160/gen 1) < /dev/null
echo $? > /workspaces/kprog-raw/agenerr160/generate.done
