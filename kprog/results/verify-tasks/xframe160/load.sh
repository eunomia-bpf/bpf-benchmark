#!/bin/bash
taskset -c 16-19 python3 /workspaces/kprog-raw/xframe160/load.py > /workspaces/kprog-raw/xframe160/load-driver.log 2>&1 < /dev/null
printf '%s\n' "$?" > /workspaces/kprog-raw/xframe160/load.exit
