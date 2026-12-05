#!/bin/bash
export PATH=/usr/local/cargo/bin:$HOME/.elan/bin:$PATH LEAN_NUM_THREADS=1
cd /workspaces/repository/kprog/formal
taskset -c 16-19 lake env lean KProgFormal/ClightRefinement/X86ProducerPushExitSource.lean > /workspaces/kprog-raw/formal103/push.log 2>&1
echo $? > /workspaces/kprog-raw/formal103/push.rc
