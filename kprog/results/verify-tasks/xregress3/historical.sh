#!/bin/bash
set -eu
cd /var/tmp/kprog-worktrees/kprog-xregress3
D=/workspaces/kprog-raw/xregress3
POINT=$1
while read -r p; do git show "$POINT:$p" > "$p"; done < "$D/historical-paths.txt"
mkdir -p "$D/$POINT"
git rev-parse "$POINT" > "$D/$POINT/source-point.txt"
bash "$D/point.sh" "$POINT"
while read -r p; do git show "HEAD:$p" > "$p"; done < "$D/historical-paths.txt"
