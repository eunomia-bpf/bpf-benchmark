#!/bin/bash
cd /workspaces/repository/kprog/formal || exit 1
export PATH=/usr/local/cargo/bin:$PATH LEAN_NUM_THREADS=2 RUSTUP_HOME=/usr/local/rustup CARGO_HOME=/usr/local/cargo
taskset -c 16-19 lake build KProgFormal.ClightRefinement.Arm64MemcpyStoreAction > /workspaces/kprog-raw/formal221/action2.log 2>&1 < /dev/null
rc=$?
echo "$rc" > /workspaces/kprog-raw/formal221/action2.exit
exit "$rc"
