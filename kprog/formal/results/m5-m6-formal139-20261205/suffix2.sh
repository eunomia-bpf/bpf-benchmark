#!/bin/bash
export PATH=$HOME/.elan/bin:$PATH LEAN_NUM_THREADS=2
cd /workspaces/repository/kprog/formal
taskset -c 16-19 lake build KProgFormal.ClightRefinement.Arm64MemcpyStoreSuffix KProgFormal.ClightRefinement.Arm64MemcpyIteration KProgFormal.ClightRefinement.Arm64MemcpyStorePhysical > /workspaces/kprog-raw/formal139/suffix2.log 2>&1 < /dev/null
echo $? > /workspaces/kprog-raw/formal139/suffix2.rc
