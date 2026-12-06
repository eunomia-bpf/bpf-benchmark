#!/bin/bash
set -u
cd /var/tmp/kprog-worktrees/kprog-copyhelper121
RAW=/workspaces/kprog-raw/copyhelper121
(ulimit -v 6291456; taskset -c 12-15 python3 kprog/verify/gen.py "$RAW/requests.tsv" "$RAW/gen" /var/tmp/kprog-tmp/copyhelper121/generation 1) > "$RAW/generation.log" 2>&1 < /dev/null
rc=$?
echo "$rc" > "$RAW/generation.exit"
if [ "$rc" -ne 0 ]; then echo "$rc" > "$RAW/pipeline.exit"; exit "$rc"; fi
python3 "$RAW/load.py" requests.tsv > "$RAW/load.log" 2>&1 < /dev/null
rc=$?
echo "$rc" > "$RAW/load.exit"
echo "$rc" > "$RAW/pipeline.exit"
