#!/bin/bash
cd /workspaces/repository/kprog/formal || exit 1
export PATH=/usr/local/cargo/bin:$PATH RUSTUP_HOME=/usr/local/rustup CARGO_HOME=/usr/local/cargo LEAN_NUM_THREADS=2
date -u +%FT%TZ > /workspaces/kprog-raw/formal210/focused3.started
taskset -c 16-19 lake build KProgFormal.ClightRefinement.Arm64CiliumCallerABIBase KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedHelperSetup KProgFormal.ClightRefinement.Arm64CiliumCallerMOVContextGPR KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedHelperEntry KProgFormal.ClightRefinement.Arm64CiliumCallerHelperEntry KProgFormal.ClightRefinement.Arm64CiliumCallerMOVHelperSetup KProgFormal.ClightRefinement.Arm64CiliumCallerHelperSetup KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedStackHelperEntry KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedABIBase KProgFormal.ClightRefinement.Arm64CiliumCallerMOVABIBase KProgFormal.ClightRefinement.Arm64MemcpyLengthCall KProgFormal.ClightRefinement.Arm64MemcpyLengthState KProgFormal.ClightRefinement.Arm64ProgramEntryConstantMovNative KProgFormal.ClightRefinement.Arm64ProgramEntryRepeatMovNative KProgFormal.ClightRefinement.Arm64ProgramEntryResultPrefix KProgFormal.ClightRefinement.Arm64ProgramEntryResultPrefixTail KProgFormal.ClightRefinement.Arm64ProgramEntryResultStackControlEntry KProgFormal.ClightRefinement.Arm64ProgramEntryResultStackPrefix KProgFormal.ClightRefinement.Arm64ProgramEntryResultStackRights > /workspaces/kprog-raw/formal210/focused3.log 2>&1 < /dev/null
status=$?
echo "$status" > /workspaces/kprog-raw/formal210/focused3.exit
date -u +%FT%TZ > /workspaces/kprog-raw/formal210/focused3.finished
exit "$status"
