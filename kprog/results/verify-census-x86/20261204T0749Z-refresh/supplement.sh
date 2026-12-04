#!/bin/bash
set -eu
R=/workspaces/kprog-raw/xcensus19
while [ ! -e "$R/generation.rc" ]; do sleep 30; done
python3 - <<'PY'
from pathlib import Path
R=Path('/workspaces/kprog-raw/xcensus19')
rows=[l.split('\t') for l in (R/'requests.tsv').read_text().splitlines()]
missing=[r for r in rows if not (R/'gen'/(r[0]+'-'+r[2])/'gen.json').exists()]
(R/'requests-supplement.tsv').write_text(''.join('\t'.join(r)+'\n' for r in missing))
print('supplement requests',len(missing),flush=True)
PY
cd /var/tmp/kprog-worktrees/kprog-xcensus19
ulimit -v 6291456
taskset -c 8-19 python3 -u kprog/verify/gen.py "$R/requests-supplement.tsv" "$R/gen" /var/tmp/kprog-tmp/xcensus19 6 < /dev/null || echo generation-errors-recorded
sha256sum kprog/x86/native_lab/native_link/target/release/native-link runner/build-llvmbpf/native_loader/packet-bounds > "$R/compiler-end.sha256"
date -u +%FT%TZ > "$R/generation-all-end.txt"
