#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-xlsframe69
(ulimit -v 6291456; taskset -c 8-11 python3 /workspaces/kprog-raw/xlsframe69/diagnostic.py)
printf "%s\n" "$?" > /workspaces/kprog-raw/xlsframe69/diagnostic.exit
