#!/bin/bash
set -u
cd /var/tmp/kprog-worktrees/kprog-xtetlimit171
(ulimit -v 6291456; taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/xtetlimit171/pair-requests.tsv /workspaces/kprog-raw/xtetlimit171/gen /var/tmp/kprog-tmp/xtetlimit171/gen 1 < /dev/null) > /workspaces/kprog-raw/xtetlimit171/generation.log 2>&1
status=$?
printf '%s\n' "$status" > /workspaces/kprog-raw/xtetlimit171/generation.exit
if [ "$status" != 0 ]; then exit "$status"; fi
python3 /workspaces/kprog-raw/xtetlimit171/frames.py > /workspaces/kprog-raw/xtetlimit171/frames.log 2>&1 < /dev/null || exit 2
python3 /workspaces/kprog-raw/xtetlimit171/load_once.py post-13aOPX > /workspaces/kprog-raw/xtetlimit171/loader-post-13aOPX.log 2>&1 < /dev/null
r1=$?
python3 /workspaces/kprog-raw/xtetlimit171/load_once.py post-1O5BCt > /workspaces/kprog-raw/xtetlimit171/loader-post-1O5BCt.log 2>&1 < /dev/null
r2=$?
printf '%s %s\n' "$r1" "$r2" > /workspaces/kprog-raw/xtetlimit171/pipeline.exit
