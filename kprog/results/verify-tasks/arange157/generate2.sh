#!/bin/bash
set -u
cd /var/tmp/kprog-worktrees/kprog-arange157
(ulimit -v 6291456; exec env ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/arange157/requests.tsv /workspaces/kprog-raw/arange157/gen2 /var/tmp/kprog-tmp/arange157/gen2 3)
rc=$?
printf '%s\n' "$rc" > /workspaces/kprog-raw/arange157/generation2.rc
exit "$rc"
