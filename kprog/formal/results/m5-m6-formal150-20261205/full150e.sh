#!/bin/bash
export PATH=/usr/local/cargo/bin:$HOME/.elan/bin:$PATH RUSTUP_HOME=/usr/local/rustup RUSTUP_TOOLCHAIN=1.98.1-x86_64-unknown-linux-gnu LEAN_NUM_THREADS=2
cd /workspaces/repository/kprog/formal
git rev-parse HEAD > /workspaces/kprog-raw/formal150/full150e-source.txt
date -u +%FT%TZ > /workspaces/kprog-raw/formal150/full150e-start.txt
taskset -c 16-19 lake build > /workspaces/kprog-raw/formal150/full150e.log 2>&1 < /dev/null
echo $? > /workspaces/kprog-raw/formal150/full150e.rc
if [ "$(cat /workspaces/kprog-raw/formal150/full150e.rc < /dev/null)" != 0 ]; then exit 1; fi
taskset -c 16-19 make check > /workspaces/kprog-raw/formal150/check150e.log 2>&1 < /dev/null
check_status=$?
echo "$check_status" > /workspaces/kprog-raw/formal150/check150e.rc
date -u +%FT%TZ > /workspaces/kprog-raw/formal150/full150e-end.txt
exit "$check_status"
