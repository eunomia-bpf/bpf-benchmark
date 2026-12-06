#!/bin/bash
while kill -0 749863 2>/dev/null && ! test -f /workspaces/kprog-raw/xframe101/generation.finished; do sleep 3; done
python3 /workspaces/kprog-raw/xframe101/after-generation-xframe102.py
status=$?
printf '%s\n' "$status" > /workspaces/kprog-raw/xframe101/finish-xframe102.exit
date -u +%FT%TZ > /workspaces/kprog-raw/xframe101/finish-xframe102.finished
exit "$status"
