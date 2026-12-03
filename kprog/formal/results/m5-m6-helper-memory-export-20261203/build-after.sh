#!/bin/bash
cd /workspaces/repository/kprog/formal || exit 2
export PATH=/usr/local/cargo/bin:/root/.elan/toolchains/leanprover--lean4---v4.35.0/bin:$PATH
export CARGO_HOME=/usr/local/cargo RUSTUP_HOME=/usr/local/rustup RUSTUP_TOOLCHAIN=1.98.1-x86_64-unknown-linux-gnu
export LEAN_NUM_THREADS=2 LAKE_OVERRIDE_LEAN=true LEAN_SYSROOT=/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal11/toolchain
ulimit -c 0
R=/workspaces/kprog-raw/formal73
while [ ! -f "$R/all-exports3.exit" ]; do sleep 5; done
if [ "$(cat "$R/all-exports3.exit")" != 0 ]; then echo 'exports3 failed'; exit 1; fi
python3 "$R/monitor.py" lake-after lake build
if python3 -c 'import json,sys;sys.exit(not json.load(open("/workspaces/kprog-raw/formal73/lake-after.json"))["memory_cutoff"])' < /dev/null; then
  echo "lake memory cutoff; next export packaging step precedes make check"
  exit 1
fi
python3 "$R/monitor.py" make-check make check
