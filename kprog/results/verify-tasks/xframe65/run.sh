#!/bin/bash
R=/workspaces/kprog-raw/xframe65
cd /var/tmp/kprog-worktrees/kprog-xframe65 || exit 1
date -u +%FT%TZ > "$R/started"
(ulimit -v 6291456; exec taskset -c 8-19 python3 "$R/generate.py") > "$R/generation.log" 2>&1 < /dev/null &
p=$!; echo "$p" > "$R/generation.pid"
wait "$p"; rc=$?; echo "$rc" > "$R/generation.exit"
date -u +%FT%TZ > "$R/generation.finished"
(ulimit -v 6291456; exec taskset -c 8-19 python3 "$R/sweep.py") > "$R/sweep.log" 2>&1 < /dev/null &
p=$!; echo "$p" > "$R/sweep.pid"
wait "$p"; rc=$?; echo "$rc" > "$R/sweep.exit"
date -u +%FT%TZ > "$R/finished"
exit "$rc"
