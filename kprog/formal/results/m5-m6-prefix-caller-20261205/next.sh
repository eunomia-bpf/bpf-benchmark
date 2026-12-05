#!/bin/bash
export PATH=/usr/local/cargo/bin:$HOME/.elan/bin:$PATH RUSTUP_HOME=/usr/local/rustup RUSTUP_TOOLCHAIN=1.98.1-x86_64-unknown-linux-gnu LEAN_NUM_THREADS=2
cd /workspaces/repository/kprog/formal
taskset -c 16-19 lake build > /workspaces/kprog-raw/formal119/full-next.log 2>&1 < /dev/null
echo $? > /workspaces/kprog-raw/formal119/full-next.rc
taskset -c 16-19 make check > /workspaces/kprog-raw/formal119/check-next.log 2>&1 < /dev/null
echo $? > /workspaces/kprog-raw/formal119/check-next.rc
date -u +%FT%TZ > /workspaces/kprog-raw/formal119/next-end.txt
