#!/bin/bash
export PATH=/usr/local/cargo/bin:$HOME/.elan/bin:$PATH RUSTUP_HOME=/usr/local/rustup RUSTUP_TOOLCHAIN=1.98.1-x86_64-unknown-linux-gnu LEAN_NUM_THREADS=2
cd /workspaces/repository/kprog/formal
taskset -c 16-19 lake env lean -o .lake/build/lib/lean/KProgFormal/ClightRefinement/Arm64RegisterReads.olean KProgFormal/ClightRefinement/Arm64RegisterReads.lean > /workspaces/kprog-raw/formal106/register.log 2>&1
rc=$?; echo $rc > /workspaces/kprog-raw/formal106/register.rc
if [ "$rc" = 0 ]; then
 taskset -c 16-19 lake env lean -o .lake/build/lib/lean/KProgFormal/ClightRefinement/Arm64MemcpyReadObserve.olean KProgFormal/ClightRefinement/Arm64MemcpyReadObserve.lean > /workspaces/kprog-raw/formal106/Arm64MemcpyReadObserve.log 2>&1
 echo $? > /workspaces/kprog-raw/formal106/Arm64MemcpyReadObserve.rc
 if [ "$(cat /workspaces/kprog-raw/formal106/Arm64MemcpyReadObserve.rc)" = 0 ]; then bash /workspaces/kprog-raw/formal106/suffix.sh; fi
fi
