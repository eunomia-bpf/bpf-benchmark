#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-copyhelper158 || exit 2
(ulimit -v 6291456; taskset -c 12-15 python3 kprog/verify/gen.py /workspaces/kprog-raw/copyhelper158/requests.tsv /workspaces/kprog-raw/copyhelper158/gen /var/tmp/kprog-tmp/copyhelper158/generation 1) < /dev/null
rc=$?
echo "$rc" > /workspaces/kprog-raw/copyhelper158/generation.exit
if [ "$rc" -ne 0 ]; then echo "$rc" > /workspaces/kprog-raw/copyhelper158/pipeline.exit; exit "$rc"; fi
python3 /workspaces/kprog-raw/copyhelper158/load.py request-0.tsv < /dev/null
rc=$?
if [ "$rc" -ne 0 ]; then echo "$rc" > /workspaces/kprog-raw/copyhelper158/pipeline.exit; exit "$rc"; fi
python3 /workspaces/kprog-raw/copyhelper158/load.py request-1.tsv < /dev/null
rc=$?
echo "$rc" > /workspaces/kprog-raw/copyhelper158/pipeline.exit
exit "$rc"
