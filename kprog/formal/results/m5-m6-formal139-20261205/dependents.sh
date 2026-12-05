#!/bin/bash
export PATH=$HOME/.elan/bin:$PATH LEAN_NUM_THREADS=2
cd /workspaces/repository/kprog/formal
taskset -c 16-19 lake build KProgFormal.ClightRefinement.Arm64MemcpyPostStore KProgFormal.ClightRefinement.Arm64MemcpyByteWrite KProgFormal.ClightRefinement.Arm64MemcpyCopyProgram KProgFormal.ClightRefinement.Arm64MemcpyLaneGates KProgFormal.ClightRefinement.Arm64MemcpyStoreSuffix > /workspaces/kprog-raw/formal139/dependents.log 2>&1 < /dev/null
echo $? > /workspaces/kprog-raw/formal139/dependents.rc
