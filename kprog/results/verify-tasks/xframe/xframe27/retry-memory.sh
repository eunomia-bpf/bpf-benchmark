#!/bin/bash
set -u
R=/workspaces/kprog-raw/xframe27
while ! test -f "$R/generate-tracee.exit"; do sleep 10; done
cd /var/tmp/kprog-worktrees/kprog-xframe27 || exit 1
ulimit -v 3700000
taskset -c 8-19 python3 kprog/verify/gen.py "$R/post-6yvtCV.tsv" "$R/gen-memory" /var/tmp/kprog-tmp/xframe27-memory 1 < /dev/null
rc=$?
echo "$rc" > "$R/generate-memory.exit"
exit "$rc"
