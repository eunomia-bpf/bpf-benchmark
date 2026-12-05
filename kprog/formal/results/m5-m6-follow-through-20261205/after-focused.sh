#!/bin/bash
while test ! -f /workspaces/kprog-raw/formal105/focused-finished.txt; do sleep 15; done
bash /workspaces/kprog-raw/formal105/check-new.sh
date -u +%FT%TZ > /workspaces/kprog-raw/formal105/new-finished.txt
