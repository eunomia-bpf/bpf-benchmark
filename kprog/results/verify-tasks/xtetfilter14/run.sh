#!/bin/bash
set -eu
ulimit -v 6291456
B=/workspaces/kprog-raw/xtetfilter14/round-stack
W=/var/tmp/kprog-worktrees/kprog-xtetfilter14
taskset -c 8-19 python3 "$W/kprog/verify/gen.py" "$B/requests.tsv" "$B/gen" /var/tmp/kprog-tmp/xtetfilter14/round-stack 3 < /dev/null
python3 "$B/finish.py" < /dev/null
