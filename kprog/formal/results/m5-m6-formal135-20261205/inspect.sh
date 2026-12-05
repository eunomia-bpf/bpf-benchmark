#!/bin/bash
export PATH=$HOME/.elan/bin:$PATH LEAN_NUM_THREADS=2
cd /workspaces/repository/kprog/formal
taskset -c 16-19 lake env bash -c 'lean -M8192 -j2 /workspaces/kprog-raw/formal135/inspect.lean' > /workspaces/kprog-raw/formal135/inspect.log 2>&1 < /dev/null
echo $? > /workspaces/kprog-raw/formal135/inspect.rc
