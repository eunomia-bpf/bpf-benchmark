#!/bin/bash
set +e
cd /var/tmp/kprog-worktrees/kprog-aframe159 || exit 2
(ulimit -v 6291456; ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/aframe54/requests.tsv /workspaces/kprog-raw/aframe159/gen /var/tmp/kprog-tmp/aframe159/gen 1 < /dev/null)
rc=$?
echo "$rc" > /workspaces/kprog-raw/aframe159/generation.rc
exit "$rc"
