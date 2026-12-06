#!/bin/bash
cd /workspaces/repository/kprog/formal || exit 1
export PATH=/usr/local/cargo/bin:$PATH RUSTUP_HOME=/usr/local/rustup CARGO_HOME=/usr/local/cargo LEAN_NUM_THREADS=2
date -u +%FT%TZ > /workspaces/kprog-raw/formal219/suffix3.started
taskset -c 16-19 lake build KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedMemoryWriterSuffix KProgFormal.ClightRefinement.Arm64CiliumCallerMOVMemoryWriterSuffix > /workspaces/kprog-raw/formal219/suffix3.log 2>&1 < /dev/null
echo "$?" > /workspaces/kprog-raw/formal219/suffix3.exit
date -u +%FT%TZ > /workspaces/kprog-raw/formal219/suffix3.finished
