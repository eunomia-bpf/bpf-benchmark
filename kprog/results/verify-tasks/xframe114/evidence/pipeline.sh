#!/bin/bash
R=/workspaces/kprog-raw/xframe114
W=/var/tmp/kprog-worktrees/kprog-xframe114
mkdir -p /var/tmp/kprog-tmp/xframe114/generate
date -u +%FT%TZ > "$R/generation.started"
(ulimit -v 6291456; taskset -c 12-19 python3 "$W/kprog/verify/gen.py" "$R/pilot.tsv" "$R/gen" /var/tmp/kprog-tmp/xframe114/generate 1) > "$R/generation.log" 2>&1 < /dev/null
status=$?
printf '%s\n' "$status" > "$R/generation.exit"
date -u +%FT%TZ > "$R/generation.finished"
if [ "$status" = 0 ]; then
 python3 "$R/load.py" > "$R/load-driver.log" 2>&1 < /dev/null
 printf '%s\n' "$?" > "$R/load.exit"
fi
date -u +%FT%TZ > "$R/pipeline.finished"
