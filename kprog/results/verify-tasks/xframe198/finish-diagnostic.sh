#!/bin/bash
R=/workspaces/kprog-raw/xframe198
D=$R/diagnostic
while [ -d /proc/1711636 ]; do
 state=$(awk '{print $3}' /proc/1711636/stat 2>/dev/null)
 [ "$state" = Z ] && break
 sleep 5
done
if [ -s "$D/full-state.log" ]; then
 python3 "$D/analyze.py" > "$D/analyze.log" 2>&1 < /dev/null
 echo $? > "$D/analyze.exit"
fi
if [ -f "$D/exit" ]; then cp "$D/exit" "$R/diagnostic-completion.exit"; fi
date -u +%FT%TZ > "$R/diagnostic-completion.utc"
