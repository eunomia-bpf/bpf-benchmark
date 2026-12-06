#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-xlsframe77
(ulimit -v 6291456; taskset -c 8-11 python3 kprog/verify/gen.py /workspaces/kprog-raw/xlsframe72/requests.tsv /workspaces/kprog-raw/xlsframe77/gen /var/tmp/kprog-tmp/xlsframe77/generation 1)
printf '%s\n' "$?" > /workspaces/kprog-raw/xlsframe77/generate.exit
