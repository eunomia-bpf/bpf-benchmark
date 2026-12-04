#!/bin/bash
export PATH=/usr/local/cargo/bin:$HOME/.elan/bin:$PATH
export RUSTUP_HOME=/usr/local/rustup RUSTUP_TOOLCHAIN=1.98.1-x86_64-unknown-linux-gnu LEAN_NUM_THREADS=2
cd /workspaces/repository/kprog/formal
taskset -c 16-19 lake build KProgFormal.ClightRefinement.Arm64MemcpyReadTag KProgFormal.ClightRefinement.Arm64MemcpyTagSetup > /workspaces/kprog-raw/formal100/tag-setup2.log 2>&1
printf '%s\n' "$?" > /workspaces/kprog-raw/formal100/tag-setup2.exit
