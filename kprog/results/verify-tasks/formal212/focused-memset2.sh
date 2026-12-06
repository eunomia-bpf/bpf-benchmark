#!/bin/bash
cd /workspaces/repository/kprog/formal || exit 1
export PATH=/usr/local/cargo/bin:$PATH RUSTUP_HOME=/usr/local/rustup CARGO_HOME=/usr/local/cargo LEAN_NUM_THREADS=2
date -u +%FT%TZ > /workspaces/kprog-raw/formal212/focused-memset2.started
taskset -c 16-19 lake build KProgFormal.ClightRefinement.Arm64MemsetLossSetup KProgFormal.ClightRefinement.Arm64MemsetStackAction > /workspaces/kprog-raw/formal212/focused-memset2.log 2>&1 < /dev/null
status=$?
echo "$status" > /workspaces/kprog-raw/formal212/focused-memset2.exit
date -u +%FT%TZ > /workspaces/kprog-raw/formal212/focused-memset2.finished
exit "$status"
