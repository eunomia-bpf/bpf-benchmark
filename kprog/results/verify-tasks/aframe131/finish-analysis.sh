#!/bin/bash
set -e
python3 /workspaces/kprog-raw/aframe131/analyze.py < /dev/null
python3 /workspaces/kprog-raw/aframe131/map-capture.py < /dev/null
python3 /workspaces/kprog-raw/aframe131/summarize.py < /dev/null
