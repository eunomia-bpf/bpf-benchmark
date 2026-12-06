#!/bin/bash
set -eu
ulimit -v 6291456
exec taskset -c 8-19 clang++-18 /var/tmp/kprog-worktrees/kprog-aframe245/kprog/arm64/optimizer_region.cpp $(llvm-config-18 --cxxflags --ldflags --libs core irreader bitwriter transformutils analysis scalaropts --system-libs) -std=c++17 -O1 -o /var/tmp/kprog-tmp/aframe245/optimizer-region-peak3
