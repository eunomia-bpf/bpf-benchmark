#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-xtetlimit92 || exit 2
raw=/workspaces/kprog-raw/xtetlimit92
git rev-parse HEAD > "$raw/source-commit.txt"
date -u +%FT%TZ > "$raw/start.utc"
(ulimit -v 6291456; taskset -c 8-19 python3 kprog/verify/gen.py "$raw/requests.tsv" "$raw/gen" /var/tmp/kprog-tmp/xtetlimit92/generate 1 < /dev/null) > "$raw/generation.log" 2>&1
generation_status=$?
echo "$generation_status" > "$raw/generation.exit"
if [ "$generation_status" -eq 0 ]; then
 python3 "$raw/load_once.py" < /dev/null > "$raw/load-driver.log" 2>&1
 echo $? > "$raw/load-driver.exit"
fi
date -u +%FT%TZ > "$raw/end.utc"
