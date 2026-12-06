#!/bin/bash
set -eu
clang++-18 /workspaces/kprog-raw/aframe236/partition_bound.cpp $(llvm-config-18 --cxxflags --ldflags --libs all --system-libs) -std=c++17 -O1 -o /var/tmp/kprog-tmp/aframe236/partition-bound-refined
ulimit -v 6291456
exec taskset -c 8-19 /var/tmp/kprog-tmp/aframe236/partition-bound-refined /var/tmp/kprog-tmp/aframe234/compact.bc -stop-before=regallocbasic -regalloc=basic -bpf-stack-size=4096
