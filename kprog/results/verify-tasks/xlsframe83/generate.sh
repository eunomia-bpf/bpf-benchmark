#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-xlsframe83 || exit 2
(ulimit -v 6291456; taskset -c 8-11 python3 kprog/verify/gen.py /workspaces/kprog-raw/xlsframe72/requests.tsv /workspaces/kprog-raw/xlsframe83/gen /var/tmp/kprog-tmp/xlsframe83/generation 1)
printf '%s\n' "$?" > /workspaces/kprog-raw/xlsframe83/generate.exit
