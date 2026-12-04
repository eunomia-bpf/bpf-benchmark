#!/bin/bash
cd /workspaces/repository/kprog/formal
export PATH=/usr/local/cargo/bin:$HOME/.elan/bin:$PATH RUSTUP_HOME=/usr/local/rustup RUSTUP_TOOLCHAIN=1.98.1-x86_64-unknown-linux-gnu LEAN_NUM_THREADS=2
for name in Arm64MemcpyLoop; do
 taskset -c 16-19 lake build KProgFormal.ClightRefinement.$name > /workspaces/kprog-raw/formal98/next18-$name.log 2>&1
 echo "next18-$name $?" >> /workspaces/kprog-raw/formal98/status
 done
taskset -c 16-19 lake build > /workspaces/kprog-raw/formal98/full18.log 2>&1
echo "full18 $?" >> /workspaces/kprog-raw/formal98/status
taskset -c 16-19 make check > /workspaces/kprog-raw/formal98/make-end.log 2>&1
echo "make-end $?" >> /workspaces/kprog-raw/formal98/status
