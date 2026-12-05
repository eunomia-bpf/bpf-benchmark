#!/bin/bash
export PATH=/usr/local/cargo/bin:$HOME/.elan/bin:$PATH LEAN_NUM_THREADS=1
cd /workspaces/repository/kprog/formal
for m in X86ProducerPushExit X86ProducerPushReturn X86ProducerPushReturnResources X86ProducerPushComplete; do
 taskset -c 16-19 lake env lean -j1 -o .lake/build/lib/lean/KProgFormal/ClightRefinement/$m.olean KProgFormal/ClightRefinement/$m.lean > /workspaces/kprog-raw/formal105/$m.log 2>&1
 rc=$?; echo $rc > /workspaces/kprog-raw/formal105/$m.rc; test $rc = 0 || exit $rc
done
bash /workspaces/kprog-raw/formal105/check-new.sh
