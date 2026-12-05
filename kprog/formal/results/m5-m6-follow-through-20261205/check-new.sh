#!/bin/bash
export PATH=/usr/local/cargo/bin:$HOME/.elan/bin:$PATH LEAN_NUM_THREADS=1
cd /workspaces/repository/kprog/formal
for module in Arm64ReadNone X86ProducerPushLocal X86ProducerPushCacheFrame X86ProducerPushGprView X86ProducerPushLocalFrame X86ProducerPushCacheBytes; do
 taskset -c 16-19 lake env lean -j1 -o .lake/build/lib/lean/KProgFormal/ClightRefinement/$module.olean KProgFormal/ClightRefinement/$module.lean > /workspaces/kprog-raw/formal105/$module.log 2>&1
 echo $? > /workspaces/kprog-raw/formal105/$module.rc
done
