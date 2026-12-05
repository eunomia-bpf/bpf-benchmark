#!/bin/bash
export PATH=$HOME/.elan/bin:$PATH LEAN_NUM_THREADS=2
cd /workspaces/repository/kprog/formal || exit 2
git rev-parse HEAD > /workspaces/kprog-raw/formal148/focused-source.txt
taskset -c 16-19 lake build KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedTableWrites > /workspaces/kprog-raw/formal148/focused.log 2>&1 < /dev/null
echo $? > /workspaces/kprog-raw/formal148/focused.rc
