#!/bin/bash
R=/workspaces/kprog-raw/formal73
bash "$R/helper-after-both.sh" > "$R/helper-fixtures.log" 2>&1
echo $? > "$R/helper-fixtures.exit"
bash "$R/memory-host.sh" > "$R/memory-fixtures.log" 2>&1
echo $? > "$R/memory-fixtures.exit"
