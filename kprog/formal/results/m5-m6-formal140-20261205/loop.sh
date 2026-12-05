#!/bin/bash
export PATH=$HOME/.elan/bin:$PATH LEAN_NUM_THREADS=2
cd /workspaces/repository/kprog/formal
(ulimit -v 8388608; taskset -c 16-19 lake build KProgFormal.ClightRefinement.Arm64MemcpyTransferLoop) > /workspaces/kprog-raw/formal140/loop.log 2>&1 < /dev/null
echo $? > /workspaces/kprog-raw/formal140/loop.rc
