#!/bin/bash
ulimit -v 6291456
/var/tmp/kprog-tmp/aframe272/live-witness /var/tmp/kprog-tmp/aframe272/order-only0.bc -stop-before=regallocbasic -regalloc=basic -bpf-stack-size=65536 > /workspaces/kprog-raw/aframe272/residual-witness.log 2>&1 < /dev/null
printf '%s\n' "$?" > /workspaces/kprog-raw/aframe272/residual-witness.rc
/var/tmp/kprog-tmp/aframe230/measure-final-frames /var/tmp/kprog-tmp/aframe272/order-only0.bc -stop-after=prologepilog -regalloc=greedy -bpf-stack-size=65536 > /workspaces/kprog-raw/aframe272/ordered-greedy-frames.log 2>&1 < /dev/null
printf '%s\n' "$?" > /workspaces/kprog-raw/aframe272/ordered-greedy-frames.rc
