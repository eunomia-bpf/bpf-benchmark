#!/bin/bash
cd /workspaces/repository/kprog/formal
export PATH=/usr/local/cargo/bin:$HOME/.elan/bin:$PATH RUSTUP_HOME=/usr/local/rustup RUSTUP_TOOLCHAIN=1.98.1-x86_64-unknown-linux-gnu LEAN_NUM_THREADS=2
taskset -c 16-19 lake build KProgFormal.ClightRefinement.X86ProducerPushDeallocate > /workspaces/kprog-raw/formal98/deallocate.log 2>&1
echo "deallocate $?" >> /workspaces/kprog-raw/formal98/status
