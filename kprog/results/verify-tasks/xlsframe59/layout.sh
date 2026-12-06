#!/bin/bash
set -e
cd /var/tmp/kprog-worktrees/kprog-xlsframe59
ulimit -v 6291456
taskset -c 8-11 python3 /workspaces/kprog-raw/xlsframe59/prepare.py
taskset -c 8-11 python3 /workspaces/kprog-raw/xlsframe59/byte-tags.py
python3 /workspaces/kprog-raw/xlsframe59/check-shadow.py
python3 /workspaces/kprog-raw/xlsframe59/check-register4.py
taskset -c 8-11 python3 /workspaces/kprog-raw/xlsframe59/pack.py
python3 /workspaces/kprog-raw/xlsframe59/measure.py /workspaces/kprog-raw/xlsframe59/direct-byte.bpf.o > /workspaces/kprog-raw/xlsframe59/frames.json
printf '0\n' > /workspaces/kprog-raw/xlsframe59/layout.exit
