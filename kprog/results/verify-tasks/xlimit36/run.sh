#!/bin/bash
set -u
R=/workspaces/kprog-raw/xlimit36
W=/var/tmp/kprog-worktrees/kprog-xlimit36
date -u +%FT%TZ > "$R/start.utc"
cd "$W"
(ulimit -v 6291456; taskset -c 8-11 python3 "$R/keep-generation.py" "$R/requests.tsv" "$R/gen" /var/tmp/kprog-tmp/xlimit36/generate 1 > "$R/generate.log" 2>&1)
echo $? > "$R/generate.exit"
python3 "$R/pipeline.py" > "$R/pipeline.log" 2>&1
echo $? > "$R/exit"
date -u +%FT%TZ > "$R/end.utc"
