#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-xtetlimit138 || exit 2
R=/workspaces/kprog-raw/xtetlimit138
(ulimit -v 6291456; taskset -c 12-19 python3 "$R/retain_gen.py" kprog/verify/gen.py "$R/pair-requests.tsv" "$R/candidate-gen" /var/tmp/kprog-tmp/xtetlimit138 1 < /dev/null) > "$R/candidate-generation.log" 2>&1
echo $? > "$R/candidate-generation.exit"
