#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-xlsframe59
(ulimit -v 6291456; taskset -c 8-11 python3 kprog/verify/gen.py /workspaces/kprog-raw/xlsframe59/requests.tsv /workspaces/kprog-raw/xlsframe59/gen /var/tmp/kprog-tmp/xlsframe59/generation 1)
printf "%s\n" "$?" > /workspaces/kprog-raw/xlsframe59/generate.exit
