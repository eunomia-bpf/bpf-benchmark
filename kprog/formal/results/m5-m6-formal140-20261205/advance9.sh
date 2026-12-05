#!/bin/bash
export PATH=$HOME/.elan/bin:$PATH LEAN_NUM_THREADS=2
cd /workspaces/repository/kprog/formal
(ulimit -v 8388608; taskset -c 16-19 lake env lean -j1 KProgFormal/ClightRefinement/Arm64MemcpyTransferAdvance.lean) > /workspaces/kprog-raw/formal140/advance9.log 2>&1 < /dev/null
echo $? > /workspaces/kprog-raw/formal140/advance9.rc
