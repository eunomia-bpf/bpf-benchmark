#!/bin/bash
cd /workspaces/repository/kprog/formal || exit 2
export PATH=/usr/local/cargo/bin:/root/.elan/toolchains/leanprover--lean4---v4.35.0/bin:$PATH
export CARGO_HOME=/usr/local/cargo RUSTUP_HOME=/usr/local/rustup RUSTUP_TOOLCHAIN=1.98.1-x86_64-unknown-linux-gnu
export LEAN_NUM_THREADS=2 LAKE_OVERRIDE_LEAN=true LEAN_SYSROOT=/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal11/toolchain
ulimit -c 0
python3 /workspaces/kprog-raw/formal74/monitor.py focused lake build KProgFormal.ClightRefinement.Arm64Nop KProgFormal.ClightRefinement.Arm64NopDeclarations KProgFormal.ClightRefinement.Arm64EntryMemory KProgFormal.ClightRefinement.Arm64MemcpyLinkProgram KProgFormal.ClightRefinement.Arm64CiliumCallerConfigHalfScalarStore KProgFormal.ClightRefinement.Arm64LinkedProgramSource
