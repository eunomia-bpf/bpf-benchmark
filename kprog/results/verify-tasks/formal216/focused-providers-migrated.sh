#!/bin/bash
cd /workspaces/repository/kprog/formal || exit 1
export PATH=/usr/local/cargo/bin:$PATH RUSTUP_HOME=/usr/local/rustup CARGO_HOME=/usr/local/cargo LEAN_NUM_THREADS=2
date -u +%FT%TZ > /workspaces/kprog-raw/formal216/focused-providers-migrated.started
taskset -c 16-19 lake build KProgFormal.ClightRefinement.Arm64CiliumCallerReturnProvider KProgFormal.ClightRefinement.Arm64CiliumCallerMOVReturnProvider > /workspaces/kprog-raw/formal216/focused-providers-migrated.log 2>&1 < /dev/null
status=$?
echo "$status" > /workspaces/kprog-raw/formal216/focused-providers-migrated.exit
date -u +%FT%TZ > /workspaces/kprog-raw/formal216/focused-providers-migrated.finished
exit "$status"
