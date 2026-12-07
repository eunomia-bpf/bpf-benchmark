#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-aframe268 || exit 1
export ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin PYTHONDONTWRITEBYTECODE=1
export PATH=/workspaces/kprog-raw/aframe268/bin:$PATH
(ulimit -v 6291456; exec taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/aframe268/requests.tsv /workspaces/kprog-raw/aframe268/generated /var/tmp/kprog-tmp/aframe268/build 1) < /dev/null
rc=$?
printf '%s\n' "$rc" > /workspaces/kprog-raw/aframe268/generation.rc
if [ -s /var/tmp/kprog-tmp/aframe268/generated-final.bc ]; then
 (ulimit -v 6291456; exec taskset -c 8-19 /var/tmp/kprog-tmp/aframe230/measure-final-frames /var/tmp/kprog-tmp/aframe268/generated-final.bc -stop-after=prologepilog -regalloc=basic -bpf-stack-size=65536) > /workspaces/kprog-raw/aframe268/new-frames.log 2>&1 < /dev/null
 printf '%s\n' "$?" > /workspaces/kprog-raw/aframe268/new-frames.rc
 (ulimit -v 6291456; exec taskset -c 8-19 /var/tmp/kprog-tmp/aframe238/segment-bound /var/tmp/kprog-tmp/aframe268/generated-final.bc -stop-before=regallocbasic -regalloc=basic -bpf-stack-size=65536) > /workspaces/kprog-raw/aframe268/new-live.log 2>&1 < /dev/null
 printf '%s\n' "$?" > /workspaces/kprog-raw/aframe268/new-live.rc
fi
printf 'done\n' > /workspaces/kprog-raw/aframe268/pipeline.done
