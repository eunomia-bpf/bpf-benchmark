#!/bin/bash
export PATH=$HOME/.elan/bin:$PATH LEAN_NUM_THREADS=1
cd /workspaces/repository/kprog/formal
(ulimit -v 8388608; taskset -c 16-19 lake env lean KProgFormal/ClightRefinement/Arm64MemcpyTransferLoop.lean) > /workspaces/kprog-raw/formal141/direct.log 2>&1 < /dev/null
echo $? > /workspaces/kprog-raw/formal141/direct.rc
