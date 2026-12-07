#!/bin/bash
set -e
cd /var/tmp/kprog-worktrees/kprog-aframe294
mkdir -p /var/tmp/kprog-tmp/aframe294
(ulimit -v 6291456; exec taskset -c 8-19 g++ -O2 -std=c++17 $(llvm-config-18 --cxxflags) kprog/arm64/optimizer_region.cpp -o /var/tmp/kprog-tmp/aframe294/optimizer-region $(llvm-config-18 --ldflags --system-libs --libs all)) < /dev/null
