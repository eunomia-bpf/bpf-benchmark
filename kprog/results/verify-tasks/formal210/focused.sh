#!/bin/bash
cd /workspaces/repository/kprog/formal || exit 1
export PATH=/usr/local/cargo/bin:$PATH RUSTUP_HOME=/usr/local/rustup CARGO_HOME=/usr/local/cargo LEAN_NUM_THREADS=2
date -u +%FT%TZ > /workspaces/kprog-raw/formal210/focused.started
taskset -c 16-19 lake build KProgFormal.ClightRefinement.Arm64ProgramEntryOrdinaryMovePath KProgFormal.ClightRefinement.Arm64MemsetSource KProgFormal.ClightRefinement.Arm64CiliumCallerEntryScalars > /workspaces/kprog-raw/formal210/focused.log 2>&1 < /dev/null
status=$?
echo "$status" > /workspaces/kprog-raw/formal210/focused.exit
date -u +%FT%TZ > /workspaces/kprog-raw/formal210/focused.finished
exit "$status"
