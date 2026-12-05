#!/bin/bash
export PATH=/usr/local/cargo/bin:$HOME/.elan/bin:$PATH RUSTUP_HOME=/usr/local/rustup RUSTUP_TOOLCHAIN=1.98.1-x86_64-unknown-linux-gnu LEAN_NUM_THREADS=2
cd /workspaces/repository/kprog/formal
git rev-parse HEAD > /workspaces/kprog-raw/formal136/full-source.txt
date -u +%FT%TZ > /workspaces/kprog-raw/formal136/full-start.txt
taskset -c 16-19 lake build > /workspaces/kprog-raw/formal136/full.log 2>&1 < /dev/null
echo $? > /workspaces/kprog-raw/formal136/full.rc
taskset -c 16-19 make check > /workspaces/kprog-raw/formal136/check.log 2>&1 < /dev/null
echo $? > /workspaces/kprog-raw/formal136/check.rc
date -u +%FT%TZ > /workspaces/kprog-raw/formal136/full-end.txt
