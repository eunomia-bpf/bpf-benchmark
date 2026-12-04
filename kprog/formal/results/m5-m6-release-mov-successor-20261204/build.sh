#!/bin/bash
export PATH=/usr/local/cargo/bin:$HOME/.elan/bin:$PATH
export RUSTUP_HOME=/usr/local/rustup RUSTUP_TOOLCHAIN=1.98.1-x86_64-unknown-linux-gnu LEAN_NUM_THREADS=2
cd /workspaces/repository/kprog/formal
start=$(date +%s)
taskset -c 16-19 lake build KProgFormal.ClightRefinement.Arm64MemsetReleaseTagComplete > /workspaces/kprog-raw/formal98/release.log 2>&1
printf 'release %s %s\n' "$?" "$(( $(date +%s)-start ))" > /workspaces/kprog-raw/formal98/status

taskset -c 16-19 lake build KProgFormal.ClightRefinement.Arm64CiliumCallerMOVMemoryWriterTag > /workspaces/kprog-raw/formal98/mov-tag.log 2>&1
printf "mov-tag %s\n" "$?" >> /workspaces/kprog-raw/formal98/status
