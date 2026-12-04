#!/bin/bash
while kill -0 201872 2>/dev/null; do sleep 5; done
cd /workspaces/repository/kprog/formal
export PATH=/usr/local/cargo/bin:$HOME/.elan/bin:$PATH RUSTUP_HOME=/usr/local/rustup RUSTUP_TOOLCHAIN=1.98.1-x86_64-unknown-linux-gnu LEAN_NUM_THREADS=2
taskset -c 16-19 make check > /workspaces/kprog-raw/formal98/make-final.log 2>&1
echo "make-final $?" >> /workspaces/kprog-raw/formal98/status
