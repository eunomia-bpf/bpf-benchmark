#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-copyhelper146 || exit 2
(ulimit -v 6291456; taskset -c 12-15 python3 kprog/verify/gen.py /workspaces/kprog-raw/copyhelper146/requests.tsv /workspaces/kprog-raw/copyhelper146/gen /var/tmp/kprog-tmp/copyhelper146/generation 1) < /dev/null
rc=$?
echo "$rc" > /workspaces/kprog-raw/copyhelper146/generation.exit
if [ "$rc" -ne 0 ]; then echo "$rc" > /workspaces/kprog-raw/copyhelper146/pipeline.exit; exit "$rc"; fi
python3 /workspaces/kprog-raw/copyhelper146/load.py < /dev/null
rc=$?
echo "$rc" > /workspaces/kprog-raw/copyhelper146/pipeline.exit
exit "$rc"
