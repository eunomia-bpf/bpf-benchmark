#!/bin/bash
cd /workspaces/repository/kprog/formal || exit 2
export PATH=/usr/local/cargo/bin:/root/.elan/toolchains/leanprover--lean4---v4.35.0/bin:$PATH
export CARGO_HOME=/usr/local/cargo RUSTUP_HOME=/usr/local/rustup RUSTUP_TOOLCHAIN=1.98.1-x86_64-unknown-linux-gnu
export LEAN_NUM_THREADS=2 LAKE_OVERRIDE_LEAN=true LEAN_SYSROOT=/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal11/toolchain
ulimit -v 8388608
R=/workspaces/kprog-raw/formal71
export TIMEFORMAT='elapsed=%R user=%U sys=%S'
git rev-parse HEAD > "$R/formal-build-head.txt"
time taskset -c 16-19 lake build > "$R/lake-build.log" 2>&1
rc=$?; echo "$rc" > "$R/lake-build.exit"
time taskset -c 16-19 make check > "$R/make-check.log" 2>&1
rc=$?; echo "$rc" > "$R/make-check.exit"
