#!/bin/bash
export PATH=/usr/local/cargo/bin:$HOME/.elan/bin:$PATH
export RUSTUP_HOME=/usr/local/rustup RUSTUP_TOOLCHAIN=1.98.1-x86_64-unknown-linux-gnu LEAN_NUM_THREADS=2
cd /workspaces/repository/kprog/formal
taskset -c 16-19 lake build > /workspaces/kprog-raw/formal100/full-final.log 2>&1
printf '%s\n' "$?" > /workspaces/kprog-raw/formal100/full-final.exit
taskset -c 16-19 make check > /workspaces/kprog-raw/formal100/check-final.log 2>&1
printf '%s\n' "$?" > /workspaces/kprog-raw/formal100/check-final.exit
