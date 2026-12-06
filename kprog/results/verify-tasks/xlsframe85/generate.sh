#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-xlsframe85 || exit 2
(ulimit -v 6291456; taskset -c 8-11 python3 kprog/verify/gen.py /workspaces/kprog-raw/xlsframe72/requests.tsv /workspaces/kprog-raw/xlsframe85/gen /var/tmp/kprog-tmp/xlsframe85/generation 1)
code=$?
printf '%s\n' "$code" > /workspaces/kprog-raw/xlsframe85/generate.exit
exit "$code"
