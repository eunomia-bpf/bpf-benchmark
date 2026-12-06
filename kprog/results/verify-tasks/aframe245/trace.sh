#!/bin/bash
set -eu
ulimit -v 6291456
clang++-18 /workspaces/kprog-raw/aframe245/pointer-trace.cpp $(llvm-config-18 --cxxflags --ldflags --libs core irreader analysis --system-libs) -std=c++17 -O1 -o /var/tmp/kprog-tmp/aframe245/pointer-trace
taskset -c 8-19 /var/tmp/kprog-tmp/aframe245/pointer-trace /var/tmp/kprog-tmp/aframe236/compact.bc > /workspaces/kprog-raw/aframe245/pointer-trace.log
