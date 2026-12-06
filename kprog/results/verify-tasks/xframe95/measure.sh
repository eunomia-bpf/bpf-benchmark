#!/bin/bash
set +e
mkdir -p /var/tmp/kprog-tmp/xframe95
(ulimit -v 6291456; exec taskset -c 8-19 python3 /workspaces/kprog-raw/xframe95/measure.py)
status=$?
printf '%s\n' "$status" > /workspaces/kprog-raw/xframe95/measure.exit
exit "$status"
