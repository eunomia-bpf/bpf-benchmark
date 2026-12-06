#!/bin/bash
cd /workspaces/repository/kprog/formal || exit 1
export PATH=/usr/local/cargo/bin:$PATH RUSTUP_HOME=/usr/local/rustup CARGO_HOME=/usr/local/cargo LEAN_NUM_THREADS=2
date -u +%FT%TZ > /workspaces/kprog-raw/formal214/focused-dependents.started
taskset -c 16-19 lake build KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedReturnSuffix KProgFormal.ClightRefinement.Arm64CiliumCallerMOVMemOffset KProgFormal.ClightRefinement.Arm64CiliumCallerMOVEntryStorePrefix KProgFormal.ClightRefinement.Arm64CiliumCallerMemoryWriterAddress > /workspaces/kprog-raw/formal214/focused-dependents.log 2>&1 < /dev/null
status=$?
echo "$status" > /workspaces/kprog-raw/formal214/focused-dependents.exit
date -u +%FT%TZ > /workspaces/kprog-raw/formal214/focused-dependents.finished
exit "$status"
