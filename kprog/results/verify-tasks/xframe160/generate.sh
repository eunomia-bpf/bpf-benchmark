#!/bin/bash
(ulimit -v 6291456; taskset -c 16-19 python3 /workspaces/kprog-raw/xframe160/generate.py) > /workspaces/kprog-raw/xframe160/generation.log 2>&1 < /dev/null
printf '%s\n' "$?" > /workspaces/kprog-raw/xframe160/generation.exit
