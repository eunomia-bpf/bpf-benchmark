#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-copyhelper171 || exit 2
(ulimit -v 6291456; taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/copyhelper171/requests.tsv /workspaces/kprog-raw/copyhelper171/gen /var/tmp/kprog-tmp/copyhelper171/generation 1) < /dev/null
rc=$?
echo "$rc" > /workspaces/kprog-raw/copyhelper171/generation.exit
if [ "$rc" -ne 0 ]; then echo "$rc" > /workspaces/kprog-raw/copyhelper171/pipeline.exit; exit "$rc"; fi
python3 /workspaces/kprog-raw/copyhelper171/load.py request-0.tsv < /dev/null
rc=$?
if [ "$rc" -ne 0 ]; then echo "$rc" > /workspaces/kprog-raw/copyhelper171/pipeline.exit; exit "$rc"; fi
python3 /workspaces/kprog-raw/copyhelper171/load.py request-1.tsv < /dev/null
rc=$?
echo "$rc" > /workspaces/kprog-raw/copyhelper171/pipeline.exit
exit "$rc"
