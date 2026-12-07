#!/bin/bash
ulimit -v 6291456
clang++-18 /workspaces/kprog-raw/aframe272/live-witness.cpp $(llvm-config-18 --cxxflags --ldflags --system-libs --libs all) -std=c++17 -O1 -o /var/tmp/kprog-tmp/aframe272/live-witness
printf '%s\n' "$?" > /workspaces/kprog-raw/aframe272/witness-build.rc
/var/tmp/kprog-tmp/aframe272/live-witness /var/tmp/kprog-tmp/aframe270/generated-final.bc -stop-before=regallocbasic -regalloc=basic -bpf-stack-size=65536 > /workspaces/kprog-raw/aframe272/witness.log 2>&1 < /dev/null
printf '%s\n' "$?" > /workspaces/kprog-raw/aframe272/witness.rc
