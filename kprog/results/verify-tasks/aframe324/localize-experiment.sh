#!/bin/bash
set -u
bash /workspaces/kprog-raw/aframe324/build-unit.sh < /dev/null || exit $?
ulimit -v 6291456
/var/tmp/kprog-worktrees/kprog-aframe324/kprog/arm64/.build/optimizer-region /var/tmp/kprog-tmp/aframe323/generated-final.bc /var/tmp/kprog-tmp/aframe324/localized.bc --localize-final-values 0 || exit $?
taskset -c 8-19 /var/tmp/kprog-tmp/aframe230/measure-final-frames /var/tmp/kprog-tmp/aframe324/localized.bc -stop-after=prologepilog -regalloc=greedy -bpf-stack-size=65536 > /workspaces/kprog-raw/aframe324/localized-frames.log 2>&1
printf '%s\n' "$?" > /workspaces/kprog-raw/aframe324/localize.rc
