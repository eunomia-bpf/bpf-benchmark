#!/bin/bash
cd /workspaces/repository/kprog/formal
export PATH=/usr/local/cargo/bin:$HOME/.elan/bin:$PATH RUSTUP_HOME=/usr/local/rustup RUSTUP_TOOLCHAIN=1.98.1-x86_64-unknown-linux-gnu LEAN_NUM_THREADS=2
for name in Arm64MemsetReturn; do
 taskset -c 16-19 lake build KProgFormal.ClightRefinement.$name > /workspaces/kprog-raw/formal98/next12-$name.log 2>&1
 echo "next12-$name $?" >> /workspaces/kprog-raw/formal98/status
 done
taskset -c 16-19 lake build > /workspaces/kprog-raw/formal98/full12.log 2>&1
echo "full12 $?" >> /workspaces/kprog-raw/formal98/status
