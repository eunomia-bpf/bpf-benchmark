#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-arefresh
ulimit -v 6291456
ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/arefresh/requests.tsv /workspaces/kprog-raw/arefresh/gen /var/tmp/kprog-tmp/arefresh/build 4 < /dev/null
rc=$?
echo "$rc" > /workspaces/kprog-raw/arefresh/generate.rc
