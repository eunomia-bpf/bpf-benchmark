#!/bin/bash
R=/workspaces/kprog-raw/xframe154
W=/var/tmp/kprog-worktrees/kprog-xframe154
mkdir -p /var/tmp/kprog-tmp/xframe154
(ulimit -v 6291456; taskset -c 16-19 python3 "$W/kprog/verify/gen.py" "$R/pilot.tsv" "$R/gen" /var/tmp/kprog-tmp/xframe154/generation 1) > "$R/generation.log" 2>&1 < /dev/null
printf '%s\n' "$?" > "$R/generation.exit"
date -u +%FT%TZ > "$R/generation.finished"
