#!/bin/bash
export PATH=$HOME/.elan/bin:$PATH LEAN_NUM_THREADS=2
cd /workspaces/repository/kprog/formal
name=sequential
module=Arm64MemcpyTransferSequential
git rev-parse HEAD > /workspaces/kprog-raw/formal142/$name-source.txt
taskset -c 16-19 lake build KProgFormal.ClightRefinement.$module > /workspaces/kprog-raw/formal142/$name.log 2>&1 < /dev/null
echo $? > /workspaces/kprog-raw/formal142/$name.rc
