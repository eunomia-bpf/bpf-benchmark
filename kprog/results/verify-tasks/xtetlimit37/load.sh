#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-xtetlimit37 || exit 2
date -u +%FT%TZ > /workspaces/kprog-raw/xtetlimit37/load.start
python3 /workspaces/kprog-raw/xtetlimit37/load.py < /dev/null
status=$?
echo "$status" > /workspaces/kprog-raw/xtetlimit37/load.exit
date -u +%FT%TZ > /workspaces/kprog-raw/xtetlimit37/load.end
exit "$status"
