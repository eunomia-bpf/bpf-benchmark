#!/bin/bash
set -e
R=/workspaces/kprog-raw/atetframe82
trap 'status=$?; echo "$status" > "$R/finish.rc"' EXIT
while [ ! -f "$R/generate.rc" ]; do sleep 5; done
[ "$(cat "$R/generate.rc")" = 0 ]
python3 "$R/inspect_b.py" < /dev/null
python3 "$R/prepare.py" < /dev/null
if [ ! -s "$R/load-requests.tsv" ]; then
 cp "$R/reuse-results.json" "$R/load-results.json"
 exit 0
fi
python3 "$R/package.py" < /dev/null
python3 "$R/dispatch.py" < /dev/null
while [ ! -f "$R/atetframe82-001-result.tar.gz" ]; do sleep 5; done
python3 "$R/collect.py" < /dev/null
