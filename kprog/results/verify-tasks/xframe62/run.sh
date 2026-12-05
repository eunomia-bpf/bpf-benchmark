#!/bin/bash
R=/workspaces/kprog-raw/xframe62
W=/var/tmp/kprog-worktrees/kprog-xframe62
cd "$W" || exit 1
date -u +%FT%TZ > "$R/started"
(ulimit -v 6291456; exec taskset -c 8-19 python3 kprog/verify/gen.py "$R/requests.tsv" "$R/gen" /var/tmp/kprog-tmp/xframe62 3) > "$R/generation.log" 2>&1 < /dev/null &
genpid=$!
printf '%s\n' "$genpid" > "$R/generation.pid"
wait "$genpid"
rc=$?
printf '%s\n' "$rc" > "$R/generation.exit"
date -u +%FT%TZ > "$R/generation.finished"
exit "$rc"
