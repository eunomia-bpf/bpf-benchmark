#!/bin/bash
bash /workspaces/kprog-raw/formal133/closure.sh
if [ "$(cat /workspaces/kprog-raw/formal133/closure.rc)" = 0 ]; then
  setsid nohup bash /workspaces/kprog-raw/formal133/full.sh > /workspaces/kprog-raw/formal133/full-driver.log 2>&1 < /dev/null &
  echo $! > /workspaces/kprog-raw/formal133/full.pid
fi
