#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-aframe125 || exit 1
(ulimit -v 6291456; ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/aframe54/requests.tsv /workspaces/kprog-raw/aframe125/gen-specialized /var/tmp/kprog-tmp/aframe125-specialized 1 < /dev/null)
rc=$?; echo "$rc" > /workspaces/kprog-raw/aframe125/generation.rc
if [ "$rc" = 0 ]; then
 python3 /workspaces/kprog-raw/aframe125/load-next.py > /workspaces/kprog-raw/aframe125/load-next.log 2>&1 < /dev/null
 echo "$?" > /workspaces/kprog-raw/aframe125/load-next.rc
fi
