#!/bin/bash
set -u
cd /var/tmp/kprog-worktrees/kprog-aframe323 || exit 1
python3 kprog/arm64/test_inline_capture.py kprog/arm64/.build/optimizer-region /var/tmp/kprog-tmp/aframe323/inline-fixtures /workspaces/kprog-raw/aframe323/inline-fixtures.json || exit $?
export ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin PYTHONDONTWRITEBYTECODE=1
export PATH=/workspaces/kprog-raw/aframe323/bin:$PATH
(ulimit -v 6291456; exec taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/aframe323/requests.tsv /workspaces/kprog-raw/aframe323/generated /var/tmp/kprog-tmp/aframe323/build 1) < /dev/null
rc=$?; printf '%s\n' "$rc" > /workspaces/kprog-raw/aframe323/generation.rc
if [ "$rc" -ne 0 ]; then exit "$rc"; fi
if [ -x /var/tmp/kprog-tmp/aframe230/measure-final-frames ] && [ -s /var/tmp/kprog-tmp/aframe323/generated-final.bc ]; then
 (ulimit -v 6291456; exec taskset -c 8-19 /var/tmp/kprog-tmp/aframe230/measure-final-frames /var/tmp/kprog-tmp/aframe323/generated-final.bc -stop-after=prologepilog -regalloc=greedy -bpf-stack-size=65536) > /workspaces/kprog-raw/aframe323/new-frames.log 2>&1 < /dev/null
 printf '%s\n' "$?" > /workspaces/kprog-raw/aframe323/new-frames.rc
fi
printf 'done\n' > /workspaces/kprog-raw/aframe323/pipeline.done
