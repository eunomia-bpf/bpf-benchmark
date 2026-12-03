#!/bin/bash
set -e
R=/workspaces/kprog-raw/acensus2/acensus23
while true; do
 python3 "$R/compare.py" < /dev/null
 python3 "$R/catalog.py" < /dev/null > "$R/catalog-latest.log"
 python3 "$R/package.py" < /dev/null
 if test -f /workspaces/kprog-raw/acensus2/acensus23/retry.done; then
  echo generation-and-retry-complete
  echo complete > "$R/schedule.done"
  break
 fi
 sleep 30
done
