#!/bin/bash
set -eu
D=/workspaces/repository/kprog/formal/results/m5-producer-push-read-chain-20261203
L=/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal11/toolchain/bin/lean
python3 - <<'PY' > "$D/provider-modules.txt"
from pathlib import Path
import json
d=Path('/workspaces/repository/kprog/formal/results/m5-producer-push-read-chain-20261203')
for row in json.loads((d/'provider-order.json').read_text()):print(row['module'].split('.')[-1])
PY
while read -r M; do
  O=/var/tmp/kprog-tmp/formal59/lean/KProgFormal/ClightRefinement/$M.olean
  if test -L "$O"; then unlink "$O"; fi
  python3 "$D/run.py" "$M-current" "$L" -j2 -o "$O" "KProgFormal/ClightRefinement/$M.lean" < /dev/null
done < "$D/provider-modules.txt"
