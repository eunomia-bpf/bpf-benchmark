#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-xtetlimit144 || exit 2
R=/workspaces/kprog-raw/xtetlimit144
(ulimit -v 6291456; taskset -c 12-15 python3 kprog/verify/gen.py "$R/pair-requests.tsv" "$R/candidate-gen" /var/tmp/kprog-tmp/xtetlimit144 1 < /dev/null) > "$R/candidate-generation.log" 2>&1
echo $? > "$R/candidate-generation.exit"
