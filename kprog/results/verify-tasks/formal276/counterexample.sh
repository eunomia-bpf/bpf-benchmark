#!/bin/bash
set -e
export PATH=/usr/local/cargo/bin:$PATH
export RUSTUP_HOME=/usr/local/rustup
export CARGO_HOME=/usr/local/cargo
export LEAN_NUM_THREADS=2
exec taskset -c 16-19 python3 /workspaces/kprog-raw/formal276/stage.py counterexample2 lake env lean -j1 /workspaces/kprog-raw/formal276/FrameCounterexample.lean
