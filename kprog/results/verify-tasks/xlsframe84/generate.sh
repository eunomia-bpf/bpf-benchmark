#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-xlsframe84 || exit 2
(ulimit -v 6291456; taskset -c 8-11 python3 kprog/verify/gen.py /workspaces/kprog-raw/xlsframe72/requests.tsv /workspaces/kprog-raw/xlsframe84/gen /var/tmp/kprog-tmp/xlsframe84/generation 1)
code=$?
printf '%s\n' "$code" > /workspaces/kprog-raw/xlsframe84/generate.exit
exit "$code"
