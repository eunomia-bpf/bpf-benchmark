#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-asubptr || exit
export ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin
ulimit -v 25165824
taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/asubptr2/requests.tsv /workspaces/kprog-raw/asubptr2/round5/gen /var/tmp/kprog-tmp/asubptr5 3 < /dev/null
rc=$?
printf '%s\n' "$rc" > /workspaces/kprog-raw/asubptr2/round5/gen.rc
