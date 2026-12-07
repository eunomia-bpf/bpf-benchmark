#!/bin/bash
(ulimit -v 6291456; exec taskset -c 12-13 clang++-18 /workspaces/kprog-raw/aframe278/color_groups.cpp $(llvm-config-18 --cxxflags --ldflags --system-libs --libs all) -std=c++17 -O1 -o /var/tmp/kprog-tmp/aframe278/color-groups) > /workspaces/kprog-raw/aframe278/groups-build.log 2>&1 < /dev/null
rc=$?; printf '%s\n' "$rc" > /workspaces/kprog-raw/aframe278/groups-build.rc
[ "$rc" -eq 0 ] || exit "$rc"
(ulimit -v 6291456; exec taskset -c 12-13 /var/tmp/kprog-tmp/aframe278/color-groups /var/tmp/kprog-tmp/aframe277/generated-final.bc -stop-before=stack-coloring -regalloc=basic -bpf-stack-size=65536) > /workspaces/kprog-raw/aframe278/groups.log 2>&1 < /dev/null
printf '%s\n' "$?" > /workspaces/kprog-raw/aframe278/groups.rc
