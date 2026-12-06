#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-xtetlimit124 || exit 2
R=/workspaces/kprog-raw/xtetlimit124
date -u +%FT%TZ > "$R/start.utc"
(ulimit -v 6291456; taskset -c 12-19 python3 kprog/verify/gen.py "$R/requests.tsv" "$R/gen" /var/tmp/kprog-tmp/xtetlimit124/generate 1 < /dev/null) > "$R/generation.log" 2>&1
echo $? > "$R/generation.exit"
python3 "$R/inspect_frames.py" > "$R/frame-check.log" 2>&1 < /dev/null
date -u +%FT%TZ > "$R/end.utc"
