#!/bin/bash
export PATH=$HOME/.elan/bin:$PATH LEAN_NUM_THREADS=2
cd /workspaces/repository/kprog/formal
taskset -c 16-19 lake env lean /workspaces/kprog-raw/formal157/inspect-postindex.lean > /workspaces/kprog-raw/formal157/inspect-postindex.log 2>&1 < /dev/null
echo $? > /workspaces/kprog-raw/formal157/inspect-postindex.rc
