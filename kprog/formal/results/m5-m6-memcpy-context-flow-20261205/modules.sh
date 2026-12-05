#!/bin/bash
export PATH=/usr/local/cargo/bin:$HOME/.elan/bin:$PATH RUSTUP_HOME=/usr/local/rustup RUSTUP_TOOLCHAIN=1.98.1-x86_64-unknown-linux-gnu LEAN_NUM_THREADS=2
cd /workspaces/repository/kprog/formal
for module in Arm64MemcpyLaneGates Arm64MemcpyReadContext Arm64MemcpyByteWrite; do
 taskset -c 16-19 lake build KProgFormal.ClightRefinement.$module > /workspaces/kprog-raw/formal102/$module.log 2>&1
 echo $? > /workspaces/kprog-raw/formal102/$module.rc
done
