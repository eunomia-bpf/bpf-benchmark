#!/bin/bash
bash /workspaces/kprog-raw/formal157/closure157c.sh < /dev/null
status=$(cat /workspaces/kprog-raw/formal157/closure157c.rc < /dev/null)
if [ "$status" != 0 ]; then echo "$status" > /workspaces/kprog-raw/formal157/confirm157c.rc; exit "$status"; fi
bash /workspaces/kprog-raw/formal157/full157.sh < /dev/null
status=$?
echo "$status" > /workspaces/kprog-raw/formal157/confirm157c.rc
exit "$status"
