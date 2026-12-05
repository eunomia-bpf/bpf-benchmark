#!/bin/bash
export PATH=$HOME/.elan/bin:$PATH LEAN_NUM_THREADS=2
cd /workspaces/repository/kprog/formal
taskset -c 16-19 lake build KProgFormal.ClightRefinement.Arm64MemsetStackAction KProgFormal.ClightRefinement.Arm64MemsetPointerRoute > /workspaces/kprog-raw/formal126/route-dependents.log 2>&1 < /dev/null
echo $? > /workspaces/kprog-raw/formal126/route-dependents.rc
