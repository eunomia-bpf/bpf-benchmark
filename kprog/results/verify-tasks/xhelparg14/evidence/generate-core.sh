#!/bin/bash
set -eu
cd /var/tmp/kprog-worktrees/kprog-xhelparg14
ulimit -v 6000000
taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/xhelparg14/core.tsv /workspaces/kprog-raw/xhelparg14/gen /var/tmp/kprog-tmp/xhelparg14/gen 2
 date -u > /workspaces/kprog-raw/xhelparg14/generation.done
