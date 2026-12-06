#!/bin/bash
cd /workspaces/repository/kprog/formal || exit 1
export PATH=/usr/local/cargo/bin:$PATH RUSTUP_HOME=/usr/local/rustup CARGO_HOME=/usr/local/cargo LEAN_NUM_THREADS=2
for group in memset sp mov; do
 case "$group" in
 memset) targets="Arm64MemsetLossSetup" ;;
 sp) targets="Arm64CiliumCallerSPWriterEntry Arm64CiliumCallerLinkedSPCall" ;;
 mov) targets="Arm64CiliumCallerMOVReaders" ;;
 esac
 args=(); for target in $targets; do args+=("KProgFormal.ClightRefinement.$target"); done
 date -u +%FT%TZ > "/workspaces/kprog-raw/formal212/focused-$group.started"
 taskset -c 16-19 lake build "${args[@]}" > "/workspaces/kprog-raw/formal212/focused-$group.log" 2>&1 < /dev/null
 status=$?
 echo "$status" > "/workspaces/kprog-raw/formal212/focused-$group.exit"
 date -u +%FT%TZ > "/workspaces/kprog-raw/formal212/focused-$group.finished"
done
