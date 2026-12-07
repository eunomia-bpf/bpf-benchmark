#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-aframe292 || exit 1
export ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin PYTHONDONTWRITEBYTECODE=1
export PATH=/workspaces/kprog-raw/aframe292/bin:$PATH
(ulimit -v 6291456; exec taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/aframe292/requests.tsv /workspaces/kprog-raw/aframe292/generated /var/tmp/kprog-tmp/aframe292/build 1) < /dev/null
rc=$?; printf '%s\n' "$rc" > /workspaces/kprog-raw/aframe292/generation.rc
if [ "$rc" -ne 0 ]; then exit "$rc"; fi
if [ -s /var/tmp/kprog-tmp/aframe292/generated-final.bc ]; then
 (ulimit -v 6291456; exec taskset -c 8-19 /var/tmp/kprog-tmp/aframe230/measure-final-frames /var/tmp/kprog-tmp/aframe292/generated-final.bc -stop-after=prologepilog -regalloc=greedy -bpf-stack-size=65536) > /workspaces/kprog-raw/aframe292/new-frames.log 2>&1 < /dev/null
 printf '%s\n' "$?" > /workspaces/kprog-raw/aframe292/new-frames.rc
 (ulimit -v 6291456; exec taskset -c 8-19 /var/tmp/kprog-tmp/aframe238/segment-bound /var/tmp/kprog-tmp/aframe292/generated-final.bc -stop-before=regallocbasic -regalloc=greedy -bpf-stack-size=65536) > /workspaces/kprog-raw/aframe292/new-live.log 2>&1 < /dev/null
 printf '%s\n' "$?" > /workspaces/kprog-raw/aframe292/new-live.rc
fi
printf 'done\n' > /workspaces/kprog-raw/aframe292/pipeline.done
