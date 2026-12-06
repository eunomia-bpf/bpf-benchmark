#!/bin/bash
cd /workspaces/repository/kprog/formal || exit 1
export PATH=/usr/local/cargo/bin:$PATH RUSTUP_HOME=/usr/local/rustup CARGO_HOME=/usr/local/cargo LEAN_NUM_THREADS=2
date -u +%FT%TZ > /workspaces/kprog-raw/formal210/focused2.started
taskset -c 16-19 lake build KProgFormal.ClightRefinement.Arm64ProgramEntryOrdinaryMoveNative KProgFormal.ClightRefinement.Arm64MemsetInputs KProgFormal.ClightRefinement.Arm64CiliumCallerScalarEntry KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedEntryScalars KProgFormal.ClightRefinement.Arm64CiliumCallerMOVEntryScalars > /workspaces/kprog-raw/formal210/focused2.log 2>&1 < /dev/null
status=$?
echo "$status" > /workspaces/kprog-raw/formal210/focused2.exit
date -u +%FT%TZ > /workspaces/kprog-raw/formal210/focused2.finished
exit "$status"
