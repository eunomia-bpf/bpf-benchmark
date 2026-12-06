#!/bin/bash
set -eu
ulimit -v 6291456
T=/var/tmp/kprog-tmp/aframe247
clang++-18 /workspaces/kprog-raw/aframe247/capture.cpp $(llvm-config-18 --cxxflags --ldflags --libs core irreader analysis --system-libs) -std=c++17 -O1 -o "$T/capture"
"$T/capture" "$T/compact.bc" > /workspaces/kprog-raw/aframe247/capture.log
