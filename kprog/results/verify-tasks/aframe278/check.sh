#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-aframe278 || exit 1
mkdir -p kprog/arm64/.build
(ulimit -v 6291456; exec taskset -c 8-11 clang++-18 kprog/arm64/optimizer_region.cpp $(llvm-config-18 --cxxflags --ldflags --system-libs --libs all) -std=c++17 -O1 -o kprog/arm64/.build/optimizer-region) > /workspaces/kprog-raw/aframe278/build.log 2>&1 < /dev/null
rc=$?; printf '%s\n' "$rc" > /workspaces/kprog-raw/aframe278/build.rc
[ "$rc" -eq 0 ] || exit "$rc"
(ulimit -v 6291456; exec taskset -c 8-11 kprog/arm64/.build/optimizer-region /var/tmp/kprog-tmp/aframe277/generated-final.bc /var/tmp/kprog-tmp/aframe278/ordered.bc --order-frame 0) > /workspaces/kprog-raw/aframe278/order.log 2>&1 < /dev/null
rc=$?; printf '%s\n' "$rc" > /workspaces/kprog-raw/aframe278/order.rc
[ "$rc" -eq 0 ] || exit "$rc"
(ulimit -v 6291456; exec taskset -c 8-11 /var/tmp/kprog-tmp/aframe230/measure-final-frames /var/tmp/kprog-tmp/aframe278/ordered.bc -stop-after=prologepilog -regalloc=basic -bpf-stack-size=65536) > /workspaces/kprog-raw/aframe278/order-frames.log 2>&1 < /dev/null
printf '%s\n' "$?" > /workspaces/kprog-raw/aframe278/order-frames.rc
