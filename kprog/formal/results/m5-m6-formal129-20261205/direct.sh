#!/bin/bash
export PATH=$HOME/.elan/bin:$PATH LEAN_NUM_THREADS=2
cd /workspaces/repository/kprog/formal
git rev-parse HEAD > /workspaces/kprog-raw/formal129/direct-source.txt
taskset -c 16-19 lake build KProgFormal.ClightRefinement.Arm64MemcpyLoop KProgFormal.ClightRefinement.Arm64MemcpyFlagMemory KProgFormal.ClightRefinement.Arm64MemcpyTransferSource > /workspaces/kprog-raw/formal129/direct.log 2>&1 < /dev/null
echo $? > /workspaces/kprog-raw/formal129/direct.rc
