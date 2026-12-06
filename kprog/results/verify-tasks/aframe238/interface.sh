#!/bin/bash
set -eu
clang++-18 /workspaces/kprog-raw/aframe238/interface.cpp $(llvm-config-18 --cxxflags --ldflags --libs core irreader analysis transformutils --system-libs) -std=c++17 -O1 -o /var/tmp/kprog-tmp/aframe238/interface
(ulimit -v 6291456; exec taskset -c 8-19 /var/tmp/kprog-tmp/aframe238/interface /var/tmp/kprog-tmp/aframe236/compact.bc)
echo complete > /workspaces/kprog-raw/aframe238/interface.done
