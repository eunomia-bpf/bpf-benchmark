#!/bin/bash
cd /workspaces/repository/kprog/formal || exit 2
R=/workspaces/kprog-raw/formal73
while [ ! -f "$R/make-check.exit" ]; do sleep 2; done
make clight-sources > "$R/pack-arm64-exports.log" 2>&1
rc=$?; echo "$rc" > "$R/pack-arm64-exports.exit"
if [ "$rc" != 0 ]; then exit "$rc"; fi
cp build/clight-package-Arm64Program.json "$R/Arm64Program-packaging.json"
export PATH=/usr/local/cargo/bin:/root/.elan/toolchains/leanprover--lean4---v4.35.0/bin:$PATH
export CARGO_HOME=/usr/local/cargo RUSTUP_HOME=/usr/local/rustup RUSTUP_TOOLCHAIN=1.98.1-x86_64-unknown-linux-gnu
export LEAN_NUM_THREADS=2 LAKE_OVERRIDE_LEAN=true LEAN_SYSROOT=/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal11/toolchain
ulimit -c 0
python3 "$R/monitor.py" lake-packaged lake build
python3 "$R/monitor.py" check-packaged make check
python3 "$R/monitor.py" root-packaged lake build +KProgFormal:olean
