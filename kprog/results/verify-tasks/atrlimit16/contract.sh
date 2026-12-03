#!/bin/bash
ulimit -v 4194304
cd /var/tmp/kprog-worktrees/kprog-atrlimit16
PYTHONDONTWRITEBYTECODE=1 taskset -c 8-19 python3 /workspaces/kprog-raw/atrlimit16/contract_ir.py < /dev/null
echo $? > /workspaces/kprog-raw/atrlimit16/contract.rc
