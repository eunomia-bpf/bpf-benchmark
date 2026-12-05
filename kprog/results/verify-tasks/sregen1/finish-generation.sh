#!/bin/bash
R=/workspaces/kprog-raw/sregen1
while [ ! -f "$R/generation.finished" ]; do sleep 15; done
python3 "$R/scan.py" < /dev/null && python3 "$R/frames.py" < /dev/null
echo $? > "$R/post-generation.exit"
date -u +%FT%TZ > "$R/post-generation.finished"
