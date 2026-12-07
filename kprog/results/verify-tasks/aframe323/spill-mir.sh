#!/bin/bash
set -u
ulimit -v 6291456
/usr/bin/llc-18 /var/tmp/kprog-tmp/aframe323/combined.bc -march=bpf -mcpu=v4 -stop-after=prologepilog -regalloc=greedy -bpf-stack-size=65536 -o /var/tmp/kprog-tmp/aframe323/combined.mir > /workspaces/kprog-raw/aframe323/spill-mir.log 2>&1
printf '%s\n' "$?" > /workspaces/kprog-raw/aframe323/spill-mir.rc
