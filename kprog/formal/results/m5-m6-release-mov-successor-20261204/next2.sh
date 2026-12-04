#!/bin/bash
cd /workspaces/repository/kprog/formal
export PATH=/usr/local/cargo/bin:$HOME/.elan/bin:$PATH RUSTUP_HOME=/usr/local/rustup RUSTUP_TOOLCHAIN=1.98.1-x86_64-unknown-linux-gnu LEAN_NUM_THREADS=2
for name in Arm64MemsetClobberRegisters Arm64CiliumCallerMOVMemoryWriterTail Arm64CiliumCallerStoreSuccessor Arm64CiliumCallerLinkedWidthEntry Arm64CiliumCallerMOVFirstSTRGuards; do
 taskset -c 16-19 lake build KProgFormal.ClightRefinement.$name > /workspaces/kprog-raw/formal98/next2-$name.log 2>&1
 echo "next2-$name $?" >> /workspaces/kprog-raw/formal98/status
 done
taskset -c 16-19 lake build > /workspaces/kprog-raw/formal98/full2.log 2>&1
echo "full2 $?" >> /workspaces/kprog-raw/formal98/status
