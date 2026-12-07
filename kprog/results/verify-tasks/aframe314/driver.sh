#!/bin/bash
set -u
R=/workspaces/kprog-raw/aframe314
bash "$R/generate.sh" < /dev/null
python3 "$R/finish.py" < /dev/null
