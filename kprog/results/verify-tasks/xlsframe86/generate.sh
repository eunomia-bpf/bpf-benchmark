#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-xlsframe86 || exit 2
(ulimit -v 6291456; taskset -c 8-11 python3 kprog/verify/gen.py /workspaces/kprog-raw/xlsframe72/requests.tsv /workspaces/kprog-raw/xlsframe86/gen-v3 /var/tmp/kprog-tmp/xlsframe86/generation-v3 1)
code=$?
printf '%s\n' "$code" > /workspaces/kprog-raw/xlsframe86/generate.exit
exit "$code"
