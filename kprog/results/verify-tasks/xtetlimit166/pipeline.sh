#!/bin/bash
set -u
cd /var/tmp/kprog-worktrees/kprog-xtetlimit166
(ulimit -v 6291456; taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/xtetlimit166/pair-requests.tsv /workspaces/kprog-raw/xtetlimit166/candidate2-gen /var/tmp/kprog-tmp/xtetlimit166/gen 1 < /dev/null) > /workspaces/kprog-raw/xtetlimit166/generation.log 2>&1
status=$?
printf '%s\n' "$status" > /workspaces/kprog-raw/xtetlimit166/generation.exit
if [ "$status" != 0 ]; then exit "$status"; fi
python3 /workspaces/kprog-raw/xtetlimit166/frames2.py > /workspaces/kprog-raw/xtetlimit166/frame-analysis.log 2>&1 < /dev/null
python3 /workspaces/kprog-raw/xtetlimit166/source_evidence.py > /workspaces/kprog-raw/xtetlimit166/source-evidence.log 2>&1 < /dev/null
python3 /workspaces/kprog-raw/xtetlimit166/load_once2.py post-13aOPX > /workspaces/kprog-raw/xtetlimit166/loader-post-13aOPX.log 2>&1 < /dev/null
r1=$?
python3 /workspaces/kprog-raw/xtetlimit166/load_once2.py post-1O5BCt > /workspaces/kprog-raw/xtetlimit166/loader-post-1O5BCt.log 2>&1 < /dev/null
r2=$?
printf '%s %s\n' "$r1" "$r2" > /workspaces/kprog-raw/xtetlimit166/pipeline.exit
