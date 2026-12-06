#!/bin/bash
set -u
cd /var/tmp/kprog-worktrees/kprog-copyhelper117
for N in 0 1; do
(ulimit -v 6291456; taskset -c 12-15 python3 kprog/verify/gen.py "/workspaces/kprog-raw/copyhelper117/requests-$N.tsv" /workspaces/kprog-raw/copyhelper117/gen /var/tmp/kprog-tmp/copyhelper117/generation 1) > "/workspaces/kprog-raw/copyhelper117/generation-$N.log" 2>&1 < /dev/null
rc=$?; echo "$rc" > "/workspaces/kprog-raw/copyhelper117/generation-$N.exit"
if [ "$rc" -ne 0 ]; then echo "$rc" > /workspaces/kprog-raw/copyhelper117/pipeline.exit; exit "$rc"; fi
python3 /workspaces/kprog-raw/copyhelper117/load.py "requests-$N.tsv" > "/workspaces/kprog-raw/copyhelper117/load-$N.log" 2>&1 < /dev/null
rc=$?; echo "$rc" > "/workspaces/kprog-raw/copyhelper117/load-$N.exit"
if [ "$rc" -ne 0 ]; then echo "$rc" > /workspaces/kprog-raw/copyhelper117/pipeline.exit; exit "$rc"; fi
done
echo 0 > /workspaces/kprog-raw/copyhelper117/pipeline.exit
