#!/bin/bash
export PATH=/usr/local/cargo/bin:$HOME/.elan/bin:$PATH RUSTUP_HOME=/usr/local/rustup RUSTUP_TOOLCHAIN=1.98.1-x86_64-unknown-linux-gnu LEAN_NUM_THREADS=2
cd /workspaces/repository/kprog/formal
git rev-parse HEAD > /workspaces/kprog-raw/formal103/check-source.txt
taskset -c 16-19 lake build > /workspaces/kprog-raw/formal103/full-close.log 2>&1
echo $? > /workspaces/kprog-raw/formal103/full-close.rc
taskset -c 16-19 make check > /workspaces/kprog-raw/formal103/check-close.log 2>&1
echo $? > /workspaces/kprog-raw/formal103/check-close.rc
