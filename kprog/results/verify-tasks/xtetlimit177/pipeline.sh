#!/bin/bash
set -u
trap 'echo $? > /workspaces/kprog-raw/xtetlimit177/job.exit' EXIT
python3 /workspaces/kprog-raw/xtetlimit177/load_once.py post-13aOPX > /workspaces/kprog-raw/xtetlimit177/loader-post-13aOPX.log 2>&1 < /dev/null
r1=$?
python3 /workspaces/kprog-raw/xtetlimit177/load_once.py post-1O5BCt > /workspaces/kprog-raw/xtetlimit177/loader-post-1O5BCt.log 2>&1 < /dev/null
r2=$?
printf '%s %s\n' "$r1" "$r2" > /workspaces/kprog-raw/xtetlimit177/pipeline.exit
