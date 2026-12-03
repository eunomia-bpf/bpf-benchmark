#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-xregress2 || exit 1
taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/xregress2/requests.tsv /workspaces/kprog-raw/xregress2/gen /var/tmp/kprog-tmp/xregress2 2 < /dev/null
rc=$?
printf '%s\n' "$rc" > /workspaces/kprog-raw/xregress2/generation.exit
exit "$rc"
