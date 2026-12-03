#!/bin/bash
R=/workspaces/kprog-raw/formal73
bash "$R/inline-host.sh" > "$R/inline-stack2.log" 2>&1
echo $? > "$R/inline-stack2.exit"
bash "$R/memory-host.sh" > "$R/memory-stack2.log" 2>&1
echo $? > "$R/memory-stack2.exit"
