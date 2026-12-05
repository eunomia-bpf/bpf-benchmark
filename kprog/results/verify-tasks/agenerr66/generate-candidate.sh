#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-agenerr66
export ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin
(ulimit -v 6291456; taskset -c 8-19 python3 /workspaces/kprog-raw/agenerr66/observe.py) < /dev/null
echo $? > /workspaces/kprog-raw/agenerr66/generate-candidate.done
