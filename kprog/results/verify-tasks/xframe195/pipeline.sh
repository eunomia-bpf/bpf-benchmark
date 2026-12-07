#!/bin/bash
R=/workspaces/kprog-raw/xframe195
W=/var/tmp/kprog-worktrees/kprog-xframe195
export PYTHONPATH="$R/hooks${PYTHONPATH:+:$PYTHONPATH}"
export PYTHONDONTWRITEBYTECODE=1
(ulimit -v 6291456; exec taskset -c 8-19 python3 "$W/kprog/verify/gen.py" "$R/pilot.tsv" "$R/gen" /var/tmp/kprog-tmp/xframe195/selected 1) > "$R/generation.log" 2>&1 < /dev/null
rc=$?
echo "$rc" > "$R/generation.exit"
if [ "$rc" = 0 ]; then
 python3 "$R/load.py" > "$R/load-driver.log" 2>&1 < /dev/null
 echo "$?" > "$R/load.exit"
fi
