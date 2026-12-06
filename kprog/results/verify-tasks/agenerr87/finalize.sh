#!/bin/bash
set -eu
R=/workspaces/kprog-raw/agenerr87
while [ ! -f "$R/pipeline.done" ]; do sleep 5; done
[ "$(cat "$R/pipeline.done" < /dev/null)" = complete ]
exec python3 "$R/finish.py" < /dev/null
