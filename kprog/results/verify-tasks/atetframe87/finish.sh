#!/bin/bash
set -eu
R=/workspaces/kprog-raw/atetframe87
trap 'status=$?; echo "$status" > "$R/finish.rc"' EXIT
while [ ! -f "$R/generate.rc" ]; do
  kill -0 $(cat "$R/generate.pid") 2>/dev/null || { echo 'generation process ended without status'; exit 2; }
  sleep 5
done
[ "$(cat "$R/generate.rc")" = 0 ]
python3 "$R/prepare.py" < /dev/null
if [ -s "$R/load-requests.tsv" ]; then
  python3 "$R/package.py" < /dev/null
  setsid nohup python3 "$R/server.py" > "$R/server.log" 2>&1 < /dev/null &
  echo $! > "$R/server.pid"
  python3 "$R/dispatch.py" < /dev/null
  while [ ! -f "$R/atetframe87-001-result.tar.gz" ]; do sleep 5; done
  python3 "$R/collect.py" < /dev/null
fi
