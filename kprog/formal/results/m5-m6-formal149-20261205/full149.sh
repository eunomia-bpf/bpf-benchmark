#!/bin/bash
export PATH=/usr/local/cargo/bin:$HOME/.elan/bin:$PATH RUSTUP_HOME=/usr/local/rustup RUSTUP_TOOLCHAIN=1.98.1-x86_64-unknown-linux-gnu LEAN_NUM_THREADS=2
cd /workspaces/repository/kprog/formal
git rev-parse HEAD > /workspaces/kprog-raw/formal149/full149-source.txt
date -u +%FT%TZ > /workspaces/kprog-raw/formal149/full149-start.txt
taskset -c 16-19 lake build > /workspaces/kprog-raw/formal149/full149.log 2>&1 < /dev/null
echo $? > /workspaces/kprog-raw/formal149/full149.rc
if [ "$(cat /workspaces/kprog-raw/formal149/full149.rc < /dev/null)" != 0 ]; then exit 1; fi
taskset -c 16-19 make check > /workspaces/kprog-raw/formal149/check149.log 2>&1 < /dev/null
check_status=$?
echo "$check_status" > /workspaces/kprog-raw/formal149/check149.rc
date -u +%FT%TZ > /workspaces/kprog-raw/formal149/full149-end.txt
exit "$check_status"
