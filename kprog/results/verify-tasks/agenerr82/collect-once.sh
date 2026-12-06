#!/bin/bash
R=/workspaces/kprog-raw/agenerr82
while ! test -f "$R/agenerr82-000-result.tar.gz"; do sleep 15; done
python3 "$R/driver.py" --collect < /dev/null
rc=$?
echo "$rc" > "$R/collect.done"
