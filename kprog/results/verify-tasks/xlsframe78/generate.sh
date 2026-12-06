#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-xlsframe78
(ulimit -v 6291456; taskset -c 8-11 python3 kprog/verify/gen.py /workspaces/kprog-raw/xlsframe72/requests.tsv /workspaces/kprog-raw/xlsframe78/gen /var/tmp/kprog-tmp/xlsframe78/generation 1)
printf '%s\n' "$?" > /workspaces/kprog-raw/xlsframe78/generate.exit
