#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-xlsframe82 || exit 2
(ulimit -v 6291456; taskset -c 8-11 python3 kprog/verify/gen.py /workspaces/kprog-raw/xlsframe72/requests.tsv /workspaces/kprog-raw/xlsframe82/gen /var/tmp/kprog-tmp/xlsframe82/generation 1)
printf '%s\n' "$?" > /workspaces/kprog-raw/xlsframe82/generate.exit
