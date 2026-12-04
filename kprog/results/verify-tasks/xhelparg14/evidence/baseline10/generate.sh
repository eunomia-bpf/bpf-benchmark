#!/bin/bash
set -eu
ulimit -v 6000000
cd /var/tmp/kprog-worktrees/kprog-xhelparg14
taskset -c 8-19 python3 /workspaces/kprog-raw/xhelparg14/baseline10/generate.py < /dev/null
date -u > /workspaces/kprog-raw/xhelparg14/baseline10/generation.done
