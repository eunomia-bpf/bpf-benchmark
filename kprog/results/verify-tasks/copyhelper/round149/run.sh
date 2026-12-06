#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-copyhelper149 || exit 2
(ulimit -v 6291456; taskset -c 12-15 python3 kprog/verify/gen.py /workspaces/kprog-raw/copyhelper149/requests.tsv /workspaces/kprog-raw/copyhelper149/gen /var/tmp/kprog-tmp/copyhelper149/generation 1) < /dev/null
rc=$?
echo "$rc" > /workspaces/kprog-raw/copyhelper149/generation.exit
if [ "$rc" -ne 0 ]; then echo "$rc" > /workspaces/kprog-raw/copyhelper149/pipeline.exit; exit "$rc"; fi
python3 /workspaces/kprog-raw/copyhelper149/load.py < /dev/null
rc=$?
echo "$rc" > /workspaces/kprog-raw/copyhelper149/pipeline.exit
exit "$rc"
