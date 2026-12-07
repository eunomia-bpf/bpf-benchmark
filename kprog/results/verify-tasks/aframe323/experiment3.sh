#!/bin/bash
set -u
ulimit -v 6291456
/usr/bin/opt-18 /var/tmp/kprog-tmp/aframe322/generated-final.bc -passes='function(instcombine<max-iterations=10>,simplifycfg,dce)' -o /var/tmp/kprog-tmp/aframe323/combined.bc
rc=$?
if [ "$rc" = 0 ]; then
 /var/tmp/kprog-tmp/aframe230/measure-final-frames /var/tmp/kprog-tmp/aframe323/combined.bc -stop-after=prologepilog -regalloc=greedy -bpf-stack-size=65536 > /workspaces/kprog-raw/aframe323/combined-frames.log 2>&1
 rc=$?
fi
printf '%s\n' "$rc" > /workspaces/kprog-raw/aframe323/experiment3.rc
