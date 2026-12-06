#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-xlsframe72
(ulimit -v 6291456; taskset -c 8-11 python3 kprog/verify/gen.py /workspaces/kprog-raw/xlsframe72/requests.tsv /workspaces/kprog-raw/xlsframe72/gen-affine /var/tmp/kprog-tmp/xlsframe72/affine 1)
printf '%s\n' "$?" > /workspaces/kprog-raw/xlsframe72/generate-affine.exit
