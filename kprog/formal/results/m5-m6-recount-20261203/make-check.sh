#!/bin/bash
cd /workspaces/repository/kprog/formal
export PATH=/usr/local/cargo/bin:/root/.elan/toolchains/leanprover--lean4---v4.35.0/bin:$PATH
export CARGO_HOME=/usr/local/cargo
export RUSTUP_HOME=/usr/local/rustup
export RUSTUP_TOOLCHAIN=1.98.1-x86_64-unknown-linux-gnu
export LEAN_NUM_THREADS=2
export LAKE_OVERRIDE_LEAN=true
export LEAN_SYSROOT=/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal11/toolchain
export TIMEFORMAT='elapsed=%R user=%U sys=%S'
time taskset -c 16-19 make check
rc=$?
echo "$rc" > results/m5-m6-recount-20261203/logs/make-check-3.exit
exit "$rc"
