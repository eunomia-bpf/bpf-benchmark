#!/bin/bash
cd /workspaces/repository/kprog/formal || exit 1
export PATH=/usr/local/cargo/bin:$PATH RUSTUP_HOME=/usr/local/rustup CARGO_HOME=/usr/local/cargo LEAN_NUM_THREADS=2
date -u +%FT%TZ > /workspaces/kprog-raw/formal215/focused-r30-dependents-migrated.started
taskset -c 16-19 lake build KProgFormal.ClightRefinement.Arm64CiliumCallerMOVReturnEntry KProgFormal.ClightRefinement.Arm64CiliumCallerMOVR30Tag KProgFormal.ClightRefinement.Arm64CiliumCallerR30Tag > /workspaces/kprog-raw/formal215/focused-r30-dependents-migrated.log 2>&1 < /dev/null
status=$?
echo "$status" > /workspaces/kprog-raw/formal215/focused-r30-dependents-migrated.exit
date -u +%FT%TZ > /workspaces/kprog-raw/formal215/focused-r30-dependents-migrated.finished
exit "$status"
