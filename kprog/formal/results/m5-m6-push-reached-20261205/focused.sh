#!/bin/bash
export PATH=/usr/local/cargo/bin:$HOME/.elan/bin:$PATH RUSTUP_HOME=/usr/local/rustup RUSTUP_TOOLCHAIN=1.98.1-x86_64-unknown-linux-gnu LEAN_NUM_THREADS=2
while kill -0 51183 2>/dev/null; do sleep 10; done
cd /workspaces/repository/kprog/formal
for module in Arm64MemcpyReadObserve X86ProducerPushExit X86ProducerPushReturn X86ProducerPushReturnResources X86ProducerPushComplete; do
  taskset -c 16-19 lake build KProgFormal.ClightRefinement.$module > /workspaces/kprog-raw/formal104/$module.log 2>&1
  echo $? > /workspaces/kprog-raw/formal104/$module.rc
done
