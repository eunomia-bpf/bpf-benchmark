#!/bin/bash
ulimit -v 6291456
cd /var/tmp/kprog-worktrees/kprog-xhelpertet
exec taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/xhelpertet/remaining.tsv /workspaces/kprog-raw/xhelpertet/candidate-gen /var/tmp/kprog-tmp/xhelpertet/remaining 2
