#!/bin/bash
export PATH=$HOME/.elan/bin:$PATH LEAN_NUM_THREADS=2
cd /workspaces/repository/kprog/formal
git rev-parse HEAD > /workspaces/kprog-raw/formal156/writer-tag-index-source.txt
taskset -c 16-19 lake build KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPWriterTagIndex19 > /workspaces/kprog-raw/formal156/writer-tag-index.log 2>&1 < /dev/null
echo $? > /workspaces/kprog-raw/formal156/writer-tag-index.rc
