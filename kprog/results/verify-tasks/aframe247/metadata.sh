#!/bin/bash
set -eu
ulimit -v 6291456
T=/var/tmp/kprog-tmp/aframe247
clang++-18 /workspaces/kprog-raw/aframe247/metadata.cpp $(llvm-config-18 --cxxflags --ldflags --libs core irreader --system-libs) -std=c++17 -O1 -o "$T/metadata"
"$T/metadata" /var/tmp/kprog-tmp/aframe245/peak3-compact.bc "$T/compact.bc" "$T/repacked-compact.bc" > /workspaces/kprog-raw/aframe247/metadata.log
