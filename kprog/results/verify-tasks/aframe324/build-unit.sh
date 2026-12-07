#!/bin/bash
set -eu
ulimit -v 6291456
cd /var/tmp/kprog-worktrees/kprog-aframe324
mkdir -p kprog/arm64/.build
clang++-18 kprog/arm64/optimizer_region.cpp $(llvm-config-18 --cxxflags --ldflags --libs core irreader bitwriter transformutils analysis --system-libs) -std=c++17 -O1 -o kprog/arm64/.build/optimizer-region
