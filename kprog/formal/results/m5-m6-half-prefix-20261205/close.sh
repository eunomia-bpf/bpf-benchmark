#!/bin/bash
export PATH=/usr/local/cargo/bin:$HOME/.elan/bin:$PATH RUSTUP_HOME=/usr/local/rustup RUSTUP_TOOLCHAIN=1.98.1-x86_64-unknown-linux-gnu LEAN_NUM_THREADS=2
cd /workspaces/repository/kprog/formal
git rev-parse HEAD > /workspaces/kprog-raw/formal110/check-source.txt
date -u +%FT%TZ > /workspaces/kprog-raw/formal110/build-start.txt
taskset -c 16-19 lake build > /workspaces/kprog-raw/formal110/full-close.log 2>&1
echo $? > /workspaces/kprog-raw/formal110/full-close.rc
taskset -c 16-19 make check > /workspaces/kprog-raw/formal110/check-close.log 2>&1
echo $? > /workspaces/kprog-raw/formal110/check-close.rc
date -u +%FT%TZ > /workspaces/kprog-raw/formal110/build-end.txt
