#!/bin/bash
set -eu
cd /var/tmp/kprog-worktrees/kprog-agenerr149
test "$(cat /workspaces/kprog-raw/agenerr149/generate3.done)" = 0
if [ "$(cat /workspaces/kprog-raw/agenerr149/generate3.done)" != 0 ]; then
 echo "Generation did not complete successfully"
 exit 1
fi
rm -f /workspaces/kprog-raw/agenerr149/port.txt
setsid nohup python3 /workspaces/kprog-raw/agenerr149/loadserver.py > /workspaces/kprog-raw/agenerr149/loadserver.log 2>&1 < /dev/null &
echo $! > /workspaces/kprog-raw/agenerr149/loadserver.pid
for n in 1 2 3 4 5; do
 [ -s /workspaces/kprog-raw/agenerr149/port.txt ] && break
 sleep 1
done
[ -s /workspaces/kprog-raw/agenerr149/port.txt ]
python3 /workspaces/kprog-raw/agenerr149/dispatch.py < /dev/null
