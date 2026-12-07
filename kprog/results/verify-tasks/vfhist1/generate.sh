#!/bin/bash
set -u
cd /var/tmp/kprog-worktrees/kprog-vfhist1
(ulimit -v 6291456; exec taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/vfhist1/requests.tsv /workspaces/kprog-raw/vfhist1/gen /var/tmp/kprog-tmp/vfhist1 3)
echo $? > /workspaces/kprog-raw/vfhist1/generation.rc
