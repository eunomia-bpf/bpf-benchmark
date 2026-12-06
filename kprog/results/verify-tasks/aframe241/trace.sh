#!/bin/bash
set -eu
ulimit -v 6291456
clang++-18 /workspaces/kprog-raw/aframe241/trace.cpp $(llvm-config-18 --cxxflags --ldflags --libs all --system-libs) -std=c++17 -O1 -o /var/tmp/kprog-tmp/aframe241/trace
exec taskset -c 8-19 /var/tmp/kprog-tmp/aframe241/trace /var/tmp/kprog-tmp/aframe236/compact.bc
