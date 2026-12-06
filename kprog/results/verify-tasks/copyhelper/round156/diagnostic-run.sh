#!/bin/bash
R=/workspaces/kprog-raw/copyhelper156/diagnostic
K=/workspaces/.agent-state/kprog-ck
date -u +%FT%TZ > "$R/start.utc"
taskset -c 8-11 vng --run "$K/build-x86/arch/x86/boot/bzImage" --cpus 4 --memory 16G --user root --rwdir "$R" --exec "bash $R/guest.sh < /dev/null"
rc=$?
echo "$rc" > "$R/exit"
date -u +%FT%TZ > "$R/end.utc"
if [ "$rc" -eq 0 ] && [ -s "$R/visits.tsv" ]; then
 python3 "$R/analyze.py" > "$R/analyze.log" 2>&1 < /dev/null
 echo $? > "$R/analyze.exit"
fi
if [ -f "$R/full-state.log" ]; then gzip "$R/full-state.log"; fi
