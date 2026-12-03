#!/bin/bash
R=/workspaces/kprog-raw/formal73
bash "$R/host-helpers.sh" > "$R/host-helpers.log" 2>&1
echo $? > "$R/host-helpers.exit"
