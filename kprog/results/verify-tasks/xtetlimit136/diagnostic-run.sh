#!/bin/bash
R=/workspaces/kprog-raw/xtetlimit136/diagnostic
K=/workspaces/.agent-state/kprog-ck
date -u +%FT%TZ > "$R/start.utc"
taskset -c 12-15 vng --run "$K/build-x86/arch/x86/boot/bzImage" --cpus 4 --memory 16G --user root --rwdir "$R" --exec "bash $R/guest.sh < /dev/null"
rc=$?
echo "$rc" > "$R/exit"
date -u +%FT%TZ > "$R/end.utc"
if [ "$rc" -eq 0 ]; then python3 "$R/analyze.py" > "$R/analyze.log" 2>&1 < /dev/null; echo "$?" > "$R/analyze.exit"; fi
if [ -f "$R/full-state.log" ]; then gzip "$R/full-state.log"; fi
python3 "$R/compare.py" > "$R/comparison.log" 2>&1 < /dev/null; echo "$?" > "$R/comparison.exit"
date -u +%FT%TZ > "$R/finished.utc"
