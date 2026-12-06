#!/bin/bash
set -e
cd /var/tmp/kprog-worktrees/kprog-xlsframe59
test "$(cat /workspaces/kprog-raw/xlsframe59/generate.exit)" = 0
test -s /var/tmp/kprog-tmp/xlsframe59/input.mir
bash /workspaces/kprog-raw/xlsframe59/layout.sh
python3 /workspaces/kprog-raw/xlsframe59/load.py
python3 /workspaces/kprog-raw/xlsframe59/summarize.py
printf '0\n' > /workspaces/kprog-raw/xlsframe59/finish.exit
