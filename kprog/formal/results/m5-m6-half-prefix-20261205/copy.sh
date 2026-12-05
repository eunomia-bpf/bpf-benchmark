#!/bin/bash
export PATH=/usr/local/cargo/bin:$HOME/.elan/bin:$PATH RUSTUP_HOME=/usr/local/rustup RUSTUP_TOOLCHAIN=1.98.1-x86_64-unknown-linux-gnu LEAN_NUM_THREADS=2
cd /workspaces/repository/kprog/formal
ulimit -v 8388608
for m in Arm64CiliumCallerConfigHalfCopy Arm64CiliumCallerConfigHalfCopyRead; do
 taskset -c 16-19 lake env lean -j1 -o .lake/build/lib/lean/KProgFormal/ClightRefinement/$m.olean KProgFormal/ClightRefinement/$m.lean > /workspaces/kprog-raw/formal110/$m.log 2>&1
 rc=$?; echo $rc > /workspaces/kprog-raw/formal110/$m.rc
 [ $rc = 0 ] || exit $rc
done
