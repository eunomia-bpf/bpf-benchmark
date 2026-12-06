#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-copyhelper157 || exit 2
(ulimit -v 6291456; taskset -c 12-15 python3 kprog/verify/gen.py /workspaces/kprog-raw/copyhelper157/requests.tsv /workspaces/kprog-raw/copyhelper157/gen /var/tmp/kprog-tmp/copyhelper157/generation 1) < /dev/null
rc=$?
echo "$rc" > /workspaces/kprog-raw/copyhelper157/generation.exit
if [ "$rc" -ne 0 ]; then echo "$rc" > /workspaces/kprog-raw/copyhelper157/pipeline.exit; exit "$rc"; fi
python3 /workspaces/kprog-raw/copyhelper157/load.py request-0.tsv < /dev/null
rc=$?
if [ "$rc" -ne 0 ]; then echo "$rc" > /workspaces/kprog-raw/copyhelper157/pipeline.exit; exit "$rc"; fi
python3 /workspaces/kprog-raw/copyhelper157/load.py request-1.tsv < /dev/null
rc=$?
echo "$rc" > /workspaces/kprog-raw/copyhelper157/pipeline.exit
exit "$rc"
