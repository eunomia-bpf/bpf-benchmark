#!/bin/bash
R=/workspaces/kprog-raw/agenerr58/step59
while ! test -f "$R/agenerr59-000-result.tar.gz"; do sleep 15; done
python3 "$R/driver.py" --collect < /dev/null
rc=$?
echo "$rc" > "$R/collect.done"
