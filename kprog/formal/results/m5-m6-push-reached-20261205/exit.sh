#!/bin/bash
export PATH=/usr/local/cargo/bin:$HOME/.elan/bin:$PATH LEAN_NUM_THREADS=2
cd /workspaces/repository/kprog/formal
taskset -c 16-19 lake env lean KProgFormal/ClightRefinement/X86ProducerPushExit.lean > /workspaces/kprog-raw/formal104/exit.log 2>&1
echo $? > /workspaces/kprog-raw/formal104/exit.rc
