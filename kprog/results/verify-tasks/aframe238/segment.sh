#!/bin/bash
set -eu
clang++-18 /workspaces/kprog-raw/aframe238/segment_bound.cpp $(llvm-config-18 --cxxflags --ldflags --libs all --system-libs) -std=c++17 -O1 -o /var/tmp/kprog-tmp/aframe238/segment-bound
(ulimit -v 6291456; exec taskset -c 8-19 /var/tmp/kprog-tmp/aframe238/segment-bound /var/tmp/kprog-tmp/aframe236/compact.bc -stop-before=regallocbasic -regalloc=basic -bpf-stack-size=4096)
echo complete > /workspaces/kprog-raw/aframe238/segment.done
