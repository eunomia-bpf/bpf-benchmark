#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-copyhelper217 || exit 2
(ulimit -v 6291456; taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/copyhelper217/requests.tsv /workspaces/kprog-raw/copyhelper217/gen-v2 /var/tmp/kprog-tmp/copyhelper217/generation-v2 1) < /dev/null
rc=$?
echo "$rc" > /workspaces/kprog-raw/copyhelper217/generation-v2.exit
if [ "$rc" -ne 0 ]; then echo "$rc" > /workspaces/kprog-raw/copyhelper217/pipeline-v2.exit; exit "$rc"; fi
python3 /workspaces/kprog-raw/copyhelper217/load.py request-0.tsv < /dev/null
rc=$?
if [ "$rc" -ne 0 ]; then echo "$rc" > /workspaces/kprog-raw/copyhelper217/pipeline-v2.exit; exit "$rc"; fi
python3 /workspaces/kprog-raw/copyhelper217/load.py request-1.tsv < /dev/null
rc=$?
echo "$rc" > /workspaces/kprog-raw/copyhelper217/pipeline-v2.exit
exit "$rc"
