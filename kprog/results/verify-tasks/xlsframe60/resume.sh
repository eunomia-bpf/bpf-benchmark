#!/bin/bash
set -e
cd /var/tmp/kprog-worktrees/kprog-xlsframe59
(ulimit -v 6291456; taskset -c 8-11 python3 /workspaces/kprog-raw/xlsframe59/pack.py)
python3 /workspaces/kprog-raw/xlsframe59/measure.py /workspaces/kprog-raw/xlsframe59/direct-byte.bpf.o > /workspaces/kprog-raw/xlsframe59/frames.json
python3 /workspaces/kprog-raw/xlsframe59/load.py
python3 /workspaces/kprog-raw/xlsframe59/summarize.py
printf '0\n' > /workspaces/kprog-raw/xlsframe60/resume.exit
