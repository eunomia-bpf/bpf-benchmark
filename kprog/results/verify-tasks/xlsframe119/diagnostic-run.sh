#!/bin/bash
set -u
R=/workspaces/kprog-raw/xlsframe119/diagnostic
K=/workspaces/.agent-state/kprog-ck
date -u +%FT%TZ > "$R/start.utc"
taskset -c 12-15 vng --run "$K/build-x86/arch/x86/boot/bzImage" --cpus 4 --memory 16G --user root --rwdir "$R" --exec "bash $R/guest.sh < /dev/null"
rc=$?; echo "$rc" > "$R/exit"
date -u +%FT%TZ > "$R/end.utc"
if [ -f "$R/full-state.log" ]; then gzip "$R/full-state.log"; fi
