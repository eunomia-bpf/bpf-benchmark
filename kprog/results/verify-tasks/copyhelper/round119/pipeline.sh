#!/bin/bash
set -u
cd /var/tmp/kprog-worktrees/kprog-copyhelper117
RAW=/workspaces/kprog-raw/copyhelper119
python3 "$RAW/load.py" requests-0.tsv > "$RAW/load-0.log" 2>&1 < /dev/null
rc=$?; echo "$rc" > "$RAW/load-0.exit"
if [ "$rc" -ne 0 ]; then echo "$rc" > "$RAW/pipeline.exit"; exit "$rc"; fi
(ulimit -v 6291456; taskset -c 12-15 python3 kprog/verify/gen.py "$RAW/requests-1.tsv" "$RAW/gen" /var/tmp/kprog-tmp/copyhelper119/generation 1) > "$RAW/generation-1.log" 2>&1 < /dev/null
rc=$?; echo "$rc" > "$RAW/generation-1.exit"
if [ "$rc" -ne 0 ]; then echo "$rc" > "$RAW/pipeline.exit"; exit "$rc"; fi
python3 "$RAW/load.py" requests-1.tsv > "$RAW/load-1.log" 2>&1 < /dev/null
rc=$?; echo "$rc" > "$RAW/load-1.exit"; echo "$rc" > "$RAW/pipeline.exit"
