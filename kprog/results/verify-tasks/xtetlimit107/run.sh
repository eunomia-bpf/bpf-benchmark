#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-xtetlimit107 || exit 2
R=/workspaces/kprog-raw/xtetlimit107
date -u +%FT%TZ > "$R/start.utc"
(ulimit -v 6291456; taskset -c 12-19 python3 kprog/verify/gen.py "$R/requests.tsv" "$R/gen" /var/tmp/kprog-tmp/xtetlimit107/generate 1 < /dev/null) > "$R/generation.log" 2>&1
echo $? > "$R/generation.exit"
if [ "$(cat "$R/generation.exit")" -eq 0 ]; then
 python3 "$R/load_once.py" > "$R/load-driver.log" 2>&1 < /dev/null
 echo $? > "$R/load-driver.exit"
fi
date -u +%FT%TZ > "$R/end.utc"
