#!/bin/bash
cd /workspaces/repository/kprog/formal || exit 2
export PATH=/usr/local/cargo/bin:/root/.elan/toolchains/leanprover--lean4---v4.35.0/bin:$PATH
export CARGO_HOME=/usr/local/cargo RUSTUP_HOME=/usr/local/rustup RUSTUP_TOOLCHAIN=1.98.1-x86_64-unknown-linux-gnu
export LEAN_NUM_THREADS=2 LAKE_OVERRIDE_LEAN=true LEAN_SYSROOT=/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal11/toolchain
ulimit -c 0
R=/workspaces/kprog-raw/formal71
export TIMEFORMAT='elapsed=%R user=%U sys=%S'
git rev-parse HEAD > "$R/formal-build-head.txt"
python3 "$R/monitor.py" lake-build-2 lake build
python3 "$R/monitor.py" make-check-2 make check
