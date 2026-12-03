#!/bin/bash
set -eu
D=/workspaces/repository/kprog/formal/results/m5-producer-body-tagword-20261203
while [ ! -f "$D/logs/X86ProducerSubReadSite-body.json" ]; do sleep 1; done
cd /workspaces/repository
python3 - <<'PY'
from pathlib import Path
for name in ['X86ProducerPushBody','X86ProducerSubBody']:
 p=Path('kprog/formal/KProgFormal/ClightRefinement')/f'{name}.lean'
 s=p.read_text();needle=f'\nend KProgFormal.ClightRefinement.{name}\n';assert s.count(needle)==1
 p.write_text(s.replace(needle,'\nend\n'+needle))
PY
bash "$D/compile.sh" scoped
