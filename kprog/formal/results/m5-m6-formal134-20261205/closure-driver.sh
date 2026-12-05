#!/bin/bash
bash /workspaces/kprog-raw/formal134/closure.sh
if [ "$(cat /workspaces/kprog-raw/formal134/closure.rc)" = 0 ]; then
  setsid nohup bash /workspaces/kprog-raw/formal134/full.sh > /workspaces/kprog-raw/formal134/full-driver.log 2>&1 < /dev/null &
  echo $! > /workspaces/kprog-raw/formal134/full.pid
fi
