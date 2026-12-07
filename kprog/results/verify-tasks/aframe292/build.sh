#!/bin/bash
set -e
cd /var/tmp/kprog-worktrees/kprog-aframe292
mkdir -p /var/tmp/kprog-tmp/aframe292
(ulimit -v 6291456; exec taskset -c 8-19 g++ -O2 -std=c++17 $(llvm-config-18 --cxxflags) kprog/arm64/optimizer_region.cpp -o /var/tmp/kprog-tmp/aframe292/optimizer-region $(llvm-config-18 --ldflags --system-libs --libs all)) < /dev/null
