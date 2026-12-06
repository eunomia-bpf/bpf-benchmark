#!/bin/bash
R=/workspaces/kprog-raw/xframe130/next
W=/var/tmp/kprog-worktrees/kprog-xframe130
install -d /var/tmp/kprog-tmp/xframe130/next
date -u +%FT%TZ > "$R/generation.started"
(ulimit -v 6291456; taskset -c 16-19 python3 "$W/kprog/verify/gen.py" "$R/pilot.tsv" "$R/gen" /var/tmp/kprog-tmp/xframe130/next 1) > "$R/generation.log" 2>&1 < /dev/null
status=$?
printf '%s\n' "$status" > "$R/generation.exit"
date -u +%FT%TZ > "$R/generation.finished"
if [ "$status" = 0 ]; then
 python3 "$R/load.py" > "$R/load-driver.log" 2>&1 < /dev/null
 printf '%s\n' "$?" > "$R/load.exit"
fi
date -u +%FT%TZ > "$R/pipeline.finished"
