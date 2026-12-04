#!/bin/bash
set -u
R=/workspaces/kprog-raw/xframe27
while ! test -f "$R/generate-memory.exit"; do sleep 10; done
cd /var/tmp/kprog-worktrees/kprog-xframe27 || exit 1
(ulimit -v 3700000; taskset -c 8-19 python3 kprog/verify/gen.py "$R/post-XxEgoz.tsv" "$R/gen-added" /var/tmp/kprog-tmp/xframe27-added 1 < /dev/null) > "$R/generate-added.log" 2>&1
rc=$?
echo "$rc" > "$R/generate-added.exit"
python3 "$R/load-pilots.py" < /dev/null
rc=$?
echo "$rc" > "$R/finish.exit"
exit "$rc"
