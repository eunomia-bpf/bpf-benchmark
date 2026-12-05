#!/bin/bash
export PATH=/usr/local/cargo/bin:$HOME/.elan/bin:$PATH RUSTUP_HOME=/usr/local/rustup RUSTUP_TOOLCHAIN=1.98.1-x86_64-unknown-linux-gnu LEAN_NUM_THREADS=2
cd /workspaces/repository/kprog/formal
for m in Arm64CiliumCallerConfigNextWidth Arm64CiliumCallerConfigHalfCopyRead; do
 taskset -c 16-19 lake env lean -o .lake/build/lib/lean/KProgFormal/ClightRefinement/$m.olean KProgFormal/ClightRefinement/$m.lean > /workspaces/kprog-raw/formal109/$m.log 2>&1
 echo $? > /workspaces/kprog-raw/formal109/$m.rc
done
