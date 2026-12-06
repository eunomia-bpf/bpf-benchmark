#!/bin/bash
set -eu
R=/workspaces/kprog-raw/atetframe92
setsid nohup bash "$R/generate.sh" > "$R/generate.log" 2>&1 < /dev/null &
echo $! > "$R/generate.pid"
setsid nohup bash "$R/finish.sh" > "$R/finish.log" 2>&1 < /dev/null &
echo $! > "$R/finish.pid"
