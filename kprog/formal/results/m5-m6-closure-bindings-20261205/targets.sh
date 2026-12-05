#!/bin/bash
export PATH=/usr/local/cargo/bin:$HOME/.elan/bin:$PATH RUSTUP_HOME=/usr/local/rustup RUSTUP_TOOLCHAIN=1.98.1-x86_64-unknown-linux-gnu LEAN_NUM_THREADS=2
cd /workspaces/repository/kprog/formal
for m in Arm64CiliumCallerLinkSite Arm64MovImmediateDispatch Arm64CntReductionSite X86ProducerSubSfStore; do
 taskset -c 16-19 lake env lean KProgFormal/ClightRefinement/$m.lean > /workspaces/kprog-raw/formal108/$m-current.log 2>&1
 echo $? > /workspaces/kprog-raw/formal108/$m-current.rc
done
