#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-aframe272 || exit 1
ulimit -v 6291456
mkdir -p kprog/arm64/.build
clang++-18 kprog/arm64/optimizer_region.cpp $(llvm-config-18 --cxxflags --ldflags --system-libs --libs all) -std=c++17 -O1 -o kprog/arm64/.build/optimizer-region
printf '%s\n' "$?" > /workspaces/kprog-raw/aframe272/build.rc
