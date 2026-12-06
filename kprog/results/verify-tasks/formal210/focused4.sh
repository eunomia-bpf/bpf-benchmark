#!/bin/bash
cd /workspaces/repository/kprog/formal || exit 1
export PATH=/usr/local/cargo/bin:$PATH RUSTUP_HOME=/usr/local/rustup CARGO_HOME=/usr/local/cargo LEAN_NUM_THREADS=2
date -u +%FT%TZ > /workspaces/kprog-raw/formal210/focused4.started
taskset -c 16-19 lake build KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedHelperSetup KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedHelperEntry KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedStackHelperEntry KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedABIBase KProgFormal.ClightRefinement.Arm64MemcpyLengthCall KProgFormal.ClightRefinement.Arm64MemcpyLengthState KProgFormal.ClightRefinement.Arm64ProgramEntryResultStackControlEntry KProgFormal.ClightRefinement.Arm64ProgramEntryResultStackPrefix KProgFormal.ClightRefinement.Arm64ProgramEntryResultStackRights KProgFormal.ClightRefinement.Arm64MemsetStart KProgFormal.ClightRefinement.Arm64MemcpyTransferSourcePrefix KProgFormal.ClightRefinement.Arm64CiliumCallerHeaderSource KProgFormal.ClightRefinement.Arm64CiliumCallerLinkSite > /workspaces/kprog-raw/formal210/focused4.log 2>&1 < /dev/null
status=$?
echo "$status" > /workspaces/kprog-raw/formal210/focused4.exit
date -u +%FT%TZ > /workspaces/kprog-raw/formal210/focused4.finished
exit "$status"
