#!/bin/bash
set -eu
B=/workspaces/kprog-raw/xtetfilter18
W=/var/tmp/kprog-worktrees/kprog-xtetfilter17
(ulimit -v 6291456; taskset -c 8-19 python3 "$W/kprog/verify/gen.py" "$B/requests.tsv" "$B/gen" /var/tmp/kprog-tmp/xtetfilter18 3 < /dev/null)
python3 "$B/finish.py" < /dev/null
