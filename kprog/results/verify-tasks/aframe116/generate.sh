#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-aframe116 || exit 1
(ulimit -v 6291456; ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/aframe54/requests.tsv /workspaces/kprog-raw/aframe116/gen-combined /var/tmp/kprog-tmp/aframe116 1 < /dev/null)
rc=$?; echo "$rc" > /workspaces/kprog-raw/aframe116/generation.rc
if [ "$rc" = 0 ]; then
 python3 /workspaces/kprog-raw/aframe116/load-next.py > /workspaces/kprog-raw/aframe116/load-next.log 2>&1 < /dev/null
 rc=$?; echo "$rc" > /workspaces/kprog-raw/aframe116/load-next.rc
fi
if [ "$rc" != 0 ]; then
 bash /workspaces/.agent-state/kprog-lanes/coordinator/wt.sh drop aframe116 > /workspaces/kprog-raw/aframe116/failure-drop.log 2>&1 < /dev/null
fi
