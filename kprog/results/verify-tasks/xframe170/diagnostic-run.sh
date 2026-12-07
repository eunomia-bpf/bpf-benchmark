#!/bin/bash
R=/workspaces/kprog-raw/xframe170/diagnostic
K=/workspaces/.agent-state/kprog-ck
date -u +%FT%TZ > "$R/start.utc"
taskset -c 16-19 vng --run "$K/build-x86/arch/x86/boot/bzImage" --cpus 4 --memory 16G --user root --rwdir "$R" --exec "bash $R/guest.sh < /dev/null"
rc=$?
printf '%s\n' "$rc" > "$R/exit"
date -u +%FT%TZ > "$R/end.utc"
if [ "$rc" -eq 0 ]; then python3 "$R/analyze.py" > "$R/analyze.log" 2>&1 < /dev/null; printf '%s\n' "$?" > "$R/analyze.exit"; fi
if [ -f "$R/full-state.log" ]; then gzip "$R/full-state.log"; fi
date -u +%FT%TZ > "$R/finished.utc"
