#!/bin/bash
export ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin
cd /var/tmp/kprog-worktrees/kprog-agenerr58
(ulimit -v 6291456; taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/agenerr58/step59/requests.tsv /workspaces/kprog-raw/agenerr58/step59/candidate /var/tmp/kprog-tmp/agenerr58/gen 1) < /dev/null
rc=$?
echo "$rc" > /workspaces/kprog-raw/agenerr58/step59/generate.done
