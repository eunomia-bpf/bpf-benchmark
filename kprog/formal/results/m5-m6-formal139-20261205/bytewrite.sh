#!/bin/bash
export PATH=$HOME/.elan/bin:$PATH LEAN_NUM_THREADS=2
cd /workspaces/repository/kprog/formal
taskset -c 16-19 lake build KProgFormal.ClightRefinement.Arm64MemcpyByteWrite KProgFormal.ClightRefinement.Arm64MemcpyByteLane KProgFormal.ClightRefinement.Arm64MemcpyByteStorage > /workspaces/kprog-raw/formal139/bytewrite.log 2>&1 < /dev/null
echo $? > /workspaces/kprog-raw/formal139/bytewrite.rc
