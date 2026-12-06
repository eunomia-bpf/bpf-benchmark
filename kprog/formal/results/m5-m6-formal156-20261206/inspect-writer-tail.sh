#!/bin/bash
export PATH=$HOME/.elan/bin:$PATH LEAN_NUM_THREADS=2
cd /workspaces/repository/kprog/formal
taskset -c 16-19 lake env lean /workspaces/kprog-raw/formal156/inspect-writer-tail.lean > /workspaces/kprog-raw/formal156/inspect-writer-tail.log 2>&1 < /dev/null
echo $? > /workspaces/kprog-raw/formal156/inspect-writer-tail.rc
