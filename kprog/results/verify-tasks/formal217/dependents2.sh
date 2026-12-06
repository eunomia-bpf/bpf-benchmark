#!/bin/bash
cd /workspaces/repository/kprog/formal || exit 1
export PATH=/usr/local/cargo/bin:$PATH RUSTUP_HOME=/usr/local/rustup CARGO_HOME=/usr/local/cargo LEAN_NUM_THREADS=2
date -u +%FT%TZ > /workspaces/kprog-raw/formal217/dependents2.started
taskset -c 16-19 lake build KProgFormal.ClightRefinement.Arm64CiliumCallerMemoryWriterAddress KProgFormal.ClightRefinement.Arm64CiliumCallerMOVMemoryWriterAddress KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedReturnSuffix > /workspaces/kprog-raw/formal217/dependents2.log 2>&1 < /dev/null
echo "$?" > /workspaces/kprog-raw/formal217/dependents2.exit
date -u +%FT%TZ > /workspaces/kprog-raw/formal217/dependents2.finished
