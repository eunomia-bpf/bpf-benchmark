#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-aframe278 || exit 1
export ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin PYTHONDONTWRITEBYTECODE=1
export PATH=/workspaces/kprog-raw/aframe278/bin:$PATH
python3 kprog/arm64/test_optimizer_region.py kprog/arm64/.build/optimizer-region /var/tmp/kprog-tmp/aframe278/full-fixtures /workspaces/kprog-raw/aframe278/full-tests.json > /workspaces/kprog-raw/aframe278/full-tests.log 2>&1 < /dev/null
rc=$?; printf '%s\n' "$rc" > /workspaces/kprog-raw/aframe278/full-tests.rc
[ "$rc" -eq 0 ] || exit "$rc"
(ulimit -v 6291456; exec taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/aframe278/requests.tsv /workspaces/kprog-raw/aframe278/generated /var/tmp/kprog-tmp/aframe278/build 1) < /dev/null
rc=$?; printf '%s\n' "$rc" > /workspaces/kprog-raw/aframe278/generation.rc
if [ -s /var/tmp/kprog-tmp/aframe278/generated-final.bc ]; then
 (ulimit -v 6291456; exec taskset -c 8-19 /var/tmp/kprog-tmp/aframe230/measure-final-frames /var/tmp/kprog-tmp/aframe278/generated-final.bc -stop-after=prologepilog -regalloc=basic -bpf-stack-size=65536) > /workspaces/kprog-raw/aframe278/new-frames.log 2>&1 < /dev/null
 printf '%s\n' "$?" > /workspaces/kprog-raw/aframe278/new-frames.rc
 (ulimit -v 6291456; exec taskset -c 8-19 /var/tmp/kprog-tmp/aframe238/segment-bound /var/tmp/kprog-tmp/aframe278/generated-final.bc -stop-before=regallocbasic -regalloc=basic -bpf-stack-size=65536) > /workspaces/kprog-raw/aframe278/new-live.log 2>&1 < /dev/null
 printf '%s\n' "$?" > /workspaces/kprog-raw/aframe278/new-live.rc
fi
printf 'done\n' > /workspaces/kprog-raw/aframe278/pipeline.done
