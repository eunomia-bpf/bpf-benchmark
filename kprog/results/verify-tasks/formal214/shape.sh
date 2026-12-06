#!/bin/bash
cd /workspaces/repository/kprog/formal || exit 1
export PATH=/usr/local/cargo/bin:$PATH RUSTUP_HOME=/usr/local/rustup CARGO_HOME=/usr/local/cargo LEAN_NUM_THREADS=2
date -u +%FT%TZ > /workspaces/kprog-raw/formal214/shape.started
taskset -c 16-19 lake env lean /var/tmp/kprog-tmp/formal214/Shape.lean > /workspaces/kprog-raw/formal214/shape.log 2>&1 < /dev/null
status=$?
echo "$status" > /workspaces/kprog-raw/formal214/shape.exit
date -u +%FT%TZ > /workspaces/kprog-raw/formal214/shape.finished
exit "$status"
