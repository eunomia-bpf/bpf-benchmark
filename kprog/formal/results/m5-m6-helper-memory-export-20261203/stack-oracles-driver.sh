#!/bin/bash
R=/workspaces/kprog-raw/formal73
bash "$R/inline-host.sh" > "$R/inline-stack.log" 2>&1
echo $? > "$R/inline-stack.exit"
bash "$R/memory-host.sh" > "$R/memory-stack.log" 2>&1
echo $? > "$R/memory-stack.exit"
