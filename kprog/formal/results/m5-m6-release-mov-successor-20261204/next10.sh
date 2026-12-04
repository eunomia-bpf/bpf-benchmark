#!/bin/bash
cd /workspaces/repository/kprog/formal
export PATH=/usr/local/cargo/bin:$HOME/.elan/bin:$PATH RUSTUP_HOME=/usr/local/rustup RUSTUP_TOOLCHAIN=1.98.1-x86_64-unknown-linux-gnu LEAN_NUM_THREADS=2
for name in Arm64MemsetClobberVectorsComplete Arm64CiliumCallerLinkedHelperEntry Arm64CiliumCallerLinkedStackHelperEntry; do
 taskset -c 16-19 lake build KProgFormal.ClightRefinement.$name > /workspaces/kprog-raw/formal98/next10-$name.log 2>&1
 echo "next10-$name $?" >> /workspaces/kprog-raw/formal98/status
 done
taskset -c 16-19 lake build > /workspaces/kprog-raw/formal98/full10.log 2>&1
echo "full10 $?" >> /workspaces/kprog-raw/formal98/status
