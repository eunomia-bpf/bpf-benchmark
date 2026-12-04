#!/bin/bash
set -eu
R=/workspaces/kprog-raw/xhelparg14
while [ ! -e "$R/round9/preflight.done" ]; do sleep 5; done
python3 "$R/round9/load.py" < /dev/null
