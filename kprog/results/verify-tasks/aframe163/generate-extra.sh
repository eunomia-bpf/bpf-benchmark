#!/bin/bash
R=/workspaces/kprog-raw/aframe163
while [ ! -f "$R/generate.rc" ]; do sleep 10; done
cd /var/tmp/kprog-worktrees/kprog-aframe163 || exit 1
export ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin
(ulimit -v 6291456; timeout --signal=TERM --kill-after=15s 7200s taskset -c 8-19 python3 kprog/verify/gen.py "$R/requests-extra.tsv" "$R/gen" /var/tmp/kprog-tmp/aframe163/extra 1)
rc=$?
printf '%s\n' "$rc" > "$R/generate-extra.rc"
printf '%s\n' "$rc" > "$R/all-generate.rc"
