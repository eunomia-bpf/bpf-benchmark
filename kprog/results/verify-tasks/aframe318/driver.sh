#!/bin/bash
set -u
R=/workspaces/kprog-raw/aframe318
bash "$R/generate.sh" < /dev/null > "$R/generation.log" 2>&1
python3 "$R/finish.py" < /dev/null
