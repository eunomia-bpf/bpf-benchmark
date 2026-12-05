#!/bin/bash
export PATH=$HOME/.elan/bin:$PATH LEAN_NUM_THREADS=2
cd /workspaces/repository/kprog/formal || exit 2
taskset -c 16-19 lake env lean /workspaces/kprog-raw/formal146/Inspect147Header.lean > /workspaces/kprog-raw/formal146/inspect147header.log 2>&1 < /dev/null
echo $? > /workspaces/kprog-raw/formal146/inspect147header.rc
