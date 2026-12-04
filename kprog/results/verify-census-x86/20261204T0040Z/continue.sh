#!/bin/bash
set -e
R=/workspaces/kprog-raw/xcensus16
P=/workspaces/kprog-raw/xcensus14
pid=$(cat "$P/generation-worker.pid")
while [ -r /proc/$pid/stat ] && [ "$(awk '{print $3}' /proc/$pid/stat)" != Z ]; do sleep 10; done
python3 - <<'CLEAN'
from pathlib import Path
import json
R=Path('/workspaces/kprog-raw/xcensus16');migration=json.loads((R/'migration.json').read_text());remaining=[]
for d in migration['deferred']:
 p=Path(d['path']);g=json.loads(p.read_text())
 if g.get('control')=='xcensus16-dispatcher-migration':p.unlink();remaining.append(d['request'])
 else:print('request completed before transfer',d['post'])
(R/'requests.tsv').write_text(''.join(row+chr(10) for row in remaining))
print('remaining requests',len(remaining),flush=True)
CLEAN
python3 "$R/load-new.py" < /dev/null
cd /var/tmp/kprog-worktrees/kprog-xcensus16
date -u +%FT%TZ > "$R/generation-start.txt"
sha256sum kprog/x86/native_lab/native_link/target/release/native-link runner/build-llvmbpf/native_loader/packet-bounds > "$R/compiler.sha256"
taskset -c 8-19 python3 kprog/verify/gen.py "$R/requests.tsv" "$R/gen" /var/tmp/kprog-tmp/xcensus16 2 < /dev/null &
pid=$!;echo "$pid" > "$R/generation-worker.pid"
set +e
wait "$pid"
rc=$?
set -e
echo "$rc" > "$R/generation.rc"
date -u +%FT%TZ > "$R/generation-end.txt"
python3 "$R/load-new.py" < /dev/null
python3 "$R/report.py" < /dev/null
bash "$R/commit-receipt.sh"
bash /workspaces/.agent-state/kprog-lanes/coordinator/wt.sh drop xcensus16 > "$R/worktree-cleanup.log" 2>&1
