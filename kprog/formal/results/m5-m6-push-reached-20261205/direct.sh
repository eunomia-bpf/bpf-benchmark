#!/bin/bash
export PATH=/usr/local/cargo/bin:$HOME/.elan/bin:$PATH LEAN_NUM_THREADS=1
cd /workspaces/repository/kprog/formal
for module in Arm64MemcpyReadObserve X86ProducerPushExit X86ProducerPushReturn X86ProducerPushReturnResources X86ProducerPushComplete; do
 taskset -c 16-19 lake env lean -j1 -o .lake/build/lib/lean/KProgFormal/ClightRefinement/$module.olean KProgFormal/ClightRefinement/$module.lean > /workspaces/kprog-raw/formal104/$module.log 2>&1
 rc=$?; echo "$rc" > /workspaces/kprog-raw/formal104/$module.rc
 test "$rc" = 0 || break
done
