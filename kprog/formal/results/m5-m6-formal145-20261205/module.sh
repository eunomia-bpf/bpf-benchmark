#!/bin/bash
export PATH=$HOME/.elan/bin:$PATH LEAN_NUM_THREADS=2
cd /workspaces/repository/kprog/formal || exit 2
name=$1
module=$2
git rev-parse HEAD > /workspaces/kprog-raw/formal145/$name-source.txt
taskset -c 16-19 lake build KProgFormal.ClightRefinement.$module > /workspaces/kprog-raw/formal145/$name.log 2>&1 < /dev/null
rc=$?
echo "$rc" > /workspaces/kprog-raw/formal145/$name.rc
exit "$rc"
