#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-xlsframe81 || exit 2
(ulimit -v 6291456; taskset -c 8-11 python3 kprog/verify/gen.py /workspaces/kprog-raw/xlsframe72/requests.tsv /workspaces/kprog-raw/xlsframe81/gen /var/tmp/kprog-tmp/xlsframe81/generation 1)
printf '%s\n' "$?" > /workspaces/kprog-raw/xlsframe81/generate.exit
