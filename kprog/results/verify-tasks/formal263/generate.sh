#!/bin/bash
set -u
cd /var/tmp/kprog-worktrees/kprog-formal263
(ulimit -v 6291456; taskset -c 16-19 python3 /workspaces/kprog-raw/formal263/generate.py)
printf '%s\n' "$?" > /workspaces/kprog-raw/formal263/generate.status
