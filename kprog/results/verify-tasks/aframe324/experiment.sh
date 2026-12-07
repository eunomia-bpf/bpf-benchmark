#!/bin/bash
set -u
ulimit -v 6291456
/usr/bin/opt-18 /var/tmp/kprog-tmp/aframe323/generated-final.bc -passes='function(sink),verify' -o /var/tmp/kprog-tmp/aframe324/sunk.bc
rc=$?
if [ "$rc" = 0 ]; then
 taskset -c 8-19 /var/tmp/kprog-tmp/aframe230/measure-final-frames /var/tmp/kprog-tmp/aframe324/sunk.bc -stop-after=prologepilog -regalloc=greedy -bpf-stack-size=65536 > /workspaces/kprog-raw/aframe324/sunk-frames.log 2>&1
 rc=$?
fi
printf '%s\n' "$rc" > /workspaces/kprog-raw/aframe324/experiment.rc
