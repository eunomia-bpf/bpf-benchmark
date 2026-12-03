#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-xmisc13
ulimit -v 6291456
exec taskset -c 18-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/xmisc12/requests.tsv /workspaces/kprog-raw/xmisc12/current13-gen /var/tmp/kprog-tmp/xmisc13/current 2
