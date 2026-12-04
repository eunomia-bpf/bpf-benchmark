#!/bin/bash
set -u
R=/workspaces/kprog-raw/xcensus21
cd /var/tmp/kprog-worktrees/kprog-xcensus21 || exit 2
ulimit -v 6291456
date -u +%FT%TZ > "$R/generation-start.txt"
sha256sum kprog/x86/native_lab/native_link/target/release/native-link runner/build-llvmbpf/native_loader/packet-bounds > "$R/compiler.sha256"
taskset -c 8-19 python3 -u kprog/verify/gen.py "$R/requests.tsv" "$R/gen" /var/tmp/kprog-tmp/xcensus21 6 < /dev/null &
echo $! > "$R/generation-worker.pid"
wait $!
echo $? > "$R/generation.rc"
date -u +%FT%TZ > "$R/generation-end.txt"
