#!/bin/bash
cd /workspaces/repository/kprog/formal
export PATH=/usr/local/cargo/bin:$HOME/.elan/bin:$PATH RUSTUP_HOME=/usr/local/rustup RUSTUP_TOOLCHAIN=1.98.1-x86_64-unknown-linux-gnu LEAN_NUM_THREADS=2
taskset -c 16-19 lake build KProgFormal.ClightRefinement.X86ProducerPushExitSource > /workspaces/kprog-raw/formal98/push-compose.log 2>&1
echo "push-compose $?" >> /workspaces/kprog-raw/formal98/status
