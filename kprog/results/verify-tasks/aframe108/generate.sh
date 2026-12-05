#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-aframe108
(ulimit -v 6291456; ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/aframe54/requests.tsv /workspaces/kprog-raw/aframe108/gen-factor2 /var/tmp/kprog-tmp/aframe108 1 < /dev/null)
rc=$?; echo "$rc" > /workspaces/kprog-raw/aframe108/generation.rc
if [ "$rc" = 0 ]; then
 python3 /workspaces/kprog-raw/aframe108/load-next.py > /workspaces/kprog-raw/aframe108/load-next.log 2>&1 < /dev/null
 echo "$?" > /workspaces/kprog-raw/aframe108/load-next.rc
fi
if [ ! -e /workspaces/kprog-raw/aframe108/load-server.pid ]; then
 bash /workspaces/.agent-state/kprog-lanes/coordinator/wt.sh drop aframe108 > /workspaces/kprog-raw/aframe108/worktree-drop.log 2>&1 < /dev/null
 echo "$?" > /workspaces/kprog-raw/aframe108/worktree-drop.rc
fi
