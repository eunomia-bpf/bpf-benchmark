#!/bin/bash
export PATH=$HOME/.elan/bin:$PATH LEAN_NUM_THREADS=2
cd /workspaces/repository/kprog/formal
git rev-parse HEAD > /workspaces/kprog-raw/formal129/flagmemory-source.txt
taskset -c 16-19 lake build KProgFormal.ClightRefinement.Arm64MemcpyFlagMemory KProgFormal.ClightRefinement.Arm64MemcpyDestinationTag > /workspaces/kprog-raw/formal129/flagmemory.log 2>&1 < /dev/null
echo $? > /workspaces/kprog-raw/formal129/flagmemory.rc
