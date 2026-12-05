#!/bin/bash
export PATH=$HOME/.elan/bin:$PATH LEAN_NUM_THREADS=2
cd /workspaces/repository/kprog/formal
git rev-parse HEAD > /workspaces/kprog-raw/formal150/guards-source.txt
taskset -c 16-19 lake build KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPGuards > /workspaces/kprog-raw/formal150/guards.log 2>&1 < /dev/null
echo $? > /workspaces/kprog-raw/formal150/guards.rc
