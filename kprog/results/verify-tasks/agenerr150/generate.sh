#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-agenerr150 || exit 1
export ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin
(ulimit -v 6291456; python3 /workspaces/kprog-raw/agenerr150/measure.py taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/agenerr150/requests.tsv /workspaces/kprog-raw/agenerr150/candidate /var/tmp/kprog-tmp/agenerr150/gen3 1) < /dev/null
echo $? > /workspaces/kprog-raw/agenerr150/generate.done
