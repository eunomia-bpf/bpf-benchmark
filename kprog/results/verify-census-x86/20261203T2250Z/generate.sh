#!/bin/bash
set -u
R=/workspaces/kprog-raw/xcensus14
P=$(cat "$R/load.pid")
while [ -r /proc/$P/stat ] && [ "$(awk '{print $3}' /proc/$P/stat)" != Z ]; do sleep 10; done
cd /var/tmp/kprog-worktrees/kprog-xcensus14 || exit 2
date -u +%FT%TZ > "$R/generation-start.txt"
sha256sum kprog/x86/native_lab/native_link/target/release/native-link runner/build-llvmbpf/native_loader/packet-bounds > "$R/compiler.sha256"
taskset -c 8-19 python3 kprog/verify/gen.py "$R/requests.tsv" "$R/gen" /var/tmp/kprog-tmp/xcensus14 2 < /dev/null &
echo $! > "$R/generation-worker.pid"
wait $!
echo $? > "$R/generation.rc"
date -u +%FT%TZ > "$R/generation-end.txt"
