#!/bin/bash
export PATH=/usr/local/cargo/bin:$HOME/.elan/bin:$PATH RUSTUP_HOME=/usr/local/rustup RUSTUP_TOOLCHAIN=1.98.1-x86_64-unknown-linux-gnu LEAN_NUM_THREADS=2
cd /workspaces/repository/kprog/formal
for m in Arm64CiliumCallerConfigHalfCopy Arm64CntReadEntry Arm64MovImmediateCall Arm64MovKeepSuffix X86ProducerSubOfStore; do
 taskset -c 16-19 lake env lean KProgFormal/ClightRefinement/$m.lean > /workspaces/kprog-raw/formal108/$m-successor.log 2>&1
 echo $? > /workspaces/kprog-raw/formal108/$m-successor.rc
done
