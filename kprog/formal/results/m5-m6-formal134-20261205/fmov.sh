#!/bin/bash
export PATH=$HOME/.elan/bin:$PATH LEAN_NUM_THREADS=2
cd /workspaces/repository/kprog/formal
taskset -c 16-19 lake build KProgFormal.ClightRefinement.Arm64FmovNumeric KProgFormal.ClightRefinement.Arm64FmovStoreEntry > /workspaces/kprog-raw/formal134/fmov.log 2>&1 < /dev/null
echo $? > /workspaces/kprog-raw/formal134/fmov.rc
