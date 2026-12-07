#!/bin/bash
(ulimit -v 6291456; exec taskset -c 12-13 clang++-18 /workspaces/kprog-raw/aframe278/object_uses_details.cpp $(llvm-config-18 --cxxflags --ldflags --system-libs --libs all) -std=c++17 -O1 -o /var/tmp/kprog-tmp/aframe278/object-uses-details) > /workspaces/kprog-raw/aframe278/object-uses-details-build.log 2>&1 < /dev/null
rc=$?; printf '%s\n' "$rc" > /workspaces/kprog-raw/aframe278/object-uses-details-build.rc
[ "$rc" -eq 0 ] || exit "$rc"
(ulimit -v 6291456; exec taskset -c 12-13 /var/tmp/kprog-tmp/aframe278/object-uses-details /var/tmp/kprog-tmp/aframe277/generated-final.bc) > /workspaces/kprog-raw/aframe278/object-uses-details.log 2>&1 < /dev/null
printf '%s\n' "$?" > /workspaces/kprog-raw/aframe278/object-uses-details.rc
