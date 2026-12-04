#!/bin/bash
ulimit -v 6291456
cd /var/tmp/kprog-worktrees/kprog-xspill
taskset -c 8-10 python3 /workspaces/kprog-raw/xspill/generate.py x86 2 > /workspaces/kprog-raw/xspill/default-x86.log 2>&1 < /dev/null &
p=$!
ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin taskset -c 8-10 python3 /workspaces/kprog-raw/xspill/generate.py arm64 1 > /workspaces/kprog-raw/xspill/default-arm64.log 2>&1 < /dev/null &
q=$!
echo "$p $q" > /workspaces/kprog-raw/xspill/generation-children.pid
wait "$p"; x=$?
wait "$q"; y=$?
echo "$x $y" > /workspaces/kprog-raw/xspill/default.exit
