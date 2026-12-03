#!/bin/bash
cd /workspaces/repository/kprog/formal || exit 2
R=/workspaces/kprog-raw/formal73
while [ ! -f "$R/check-packaged.exit" ]; do sleep 2; done
make clight-sources > "$R/pack-addressing-exports.log" 2>&1
rc=$?; echo "$rc" > "$R/pack-addressing-exports.exit"
if [ "$rc" != 0 ]; then exit "$rc"; fi
cp build/clight-package-Arm64Addressing.json "$R/Arm64Addressing-packaging.json"
export PATH=/usr/local/cargo/bin:/root/.elan/toolchains/leanprover--lean4---v4.35.0/bin:$PATH
export CARGO_HOME=/usr/local/cargo RUSTUP_HOME=/usr/local/rustup RUSTUP_TOOLCHAIN=1.98.1-x86_64-unknown-linux-gnu
export LEAN_NUM_THREADS=2 LAKE_OVERRIDE_LEAN=true LEAN_SYSROOT=/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal11/toolchain
ulimit -c 0
python3 "$R/monitor.py" lake-addressed lake build
if python3 -c 'import json,sys;sys.exit(not json.load(open("/workspaces/kprog-raw/formal73/lake-addressed.json"))["memory_cutoff"])' < /dev/null; then
  echo 'lake memory cutoff; next packaging step precedes full check and root build'
  exit 1
fi
python3 "$R/monitor.py" check-addressed make check
python3 "$R/monitor.py" root-addressed lake build +KProgFormal:olean
