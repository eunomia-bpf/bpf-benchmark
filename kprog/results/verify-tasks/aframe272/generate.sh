#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-aframe272 || exit 1
bash /workspaces/kprog-raw/aframe272/build.sh < /dev/null > /workspaces/kprog-raw/aframe272/final-build.log 2>&1
if [ "$(cat /workspaces/kprog-raw/aframe272/build.rc)" != 0 ]; then exit 1; fi
(ulimit -v 6291456; PYTHONDONTWRITEBYTECODE=1 taskset -c 8-19 python3 kprog/arm64/test_optimizer_region.py kprog/arm64/.build/optimizer-region /var/tmp/kprog-tmp/aframe272/final-fixtures /workspaces/kprog-raw/aframe272/final-tests.json) > /workspaces/kprog-raw/aframe272/final-tests.log 2>&1 < /dev/null
rc=$?
printf '%s\n' "$rc" > /workspaces/kprog-raw/aframe272/final-tests.rc
if [ "$rc" != 0 ]; then exit "$rc"; fi
cd /var/tmp/kprog-worktrees/kprog-aframe272 || exit 1
export ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin PYTHONDONTWRITEBYTECODE=1
export PATH=/workspaces/kprog-raw/aframe272/bin:$PATH
(ulimit -v 6291456; exec taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/aframe272/requests.tsv /workspaces/kprog-raw/aframe272/generated /var/tmp/kprog-tmp/aframe272/build 1) < /dev/null
rc=$?
printf '%s\n' "$rc" > /workspaces/kprog-raw/aframe272/generation.rc
if [ -s /var/tmp/kprog-tmp/aframe272/generated-final.bc ]; then
 (ulimit -v 6291456; exec taskset -c 8-19 /var/tmp/kprog-tmp/aframe230/measure-final-frames /var/tmp/kprog-tmp/aframe272/generated-final.bc -stop-after=prologepilog -regalloc=basic -bpf-stack-size=65536) > /workspaces/kprog-raw/aframe272/new-frames.log 2>&1 < /dev/null
 printf '%s\n' "$?" > /workspaces/kprog-raw/aframe272/new-frames.rc
 (ulimit -v 6291456; exec taskset -c 8-19 /var/tmp/kprog-tmp/aframe238/segment-bound /var/tmp/kprog-tmp/aframe272/generated-final.bc -stop-before=regallocbasic -regalloc=basic -bpf-stack-size=65536) > /workspaces/kprog-raw/aframe272/new-live.log 2>&1 < /dev/null
 printf '%s\n' "$?" > /workspaces/kprog-raw/aframe272/new-live.rc
fi
printf 'done\n' > /workspaces/kprog-raw/aframe272/pipeline.done
