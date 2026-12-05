#!/bin/bash
export PATH=$HOME/.elan/bin:$PATH LEAN_NUM_THREADS=2
cd /workspaces/repository/kprog/formal
(ulimit -s 8192; taskset -c 16-19 lake build KProgFormal.ClightRefinement.Arm64MemsetTagTransferBackedge) > /workspaces/kprog-raw/formal136/backedge.log 2>&1 < /dev/null
echo $? > /workspaces/kprog-raw/formal136/backedge.rc
