#!/bin/bash
cd /workspaces/repository/kprog/formal
export PATH=/root/.elan/toolchains/leanprover--lean4---v4.35.0/bin:$PATH
export LEAN_NUM_THREADS=2
export LAKE_OVERRIDE_LEAN=true
export LEAN_SYSROOT=/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal11/toolchain
export TIMEFORMAT='elapsed=%R user=%U sys=%S'
time taskset -c 16-19 lake build
rc=$?
echo "$rc" > results/m5-m6-recount-20261203/logs/lake-before-2.exit
exit "$rc"
