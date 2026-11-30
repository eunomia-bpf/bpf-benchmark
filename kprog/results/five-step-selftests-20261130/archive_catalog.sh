#!/bin/bash
set -euo pipefail
cd /workspaces/repository
raw=/workspaces/kprog-raw/perf/five-step-selftests-20261130/oversized-preserved
out=kprog/results/five-step-selftests-20261130/compile-passed
date -u +%FT%TZ > "$raw/archive-started"
trap 'status=$?; printf "%s\n" "$status" > "$raw/archive-exit-code"; date -u +%FT%TZ > "$raw/archive-finished"' EXIT
zstd -T1 -3 -c "$raw/programs-published-copy.json" | split -b 48000000 - "$out/programs-full.json.zst.part-"
cat "$out"/programs-full.json.zst.part-* | zstd -q -d -c | cmp - "$raw/programs-published-copy.json"
python3 - <<'PY'
import json
from pathlib import Path
out=Path('kprog/results/five-step-selftests-20261130/compile-passed')
p=out/'catalog-storage.json'
r=json.loads(p.read_text())
parts=sorted(out.glob('programs-full.json.zst.part-*'))
r.update(compressed_parts=[p.name for p in parts], compressed_bytes=sum(p.stat().st_size for p in parts), archive_byte_comparison='passed on complete detached rebuild', first_attempt='truncated archive retained under oversized-preserved/interrupted-programs-full.json.zst.part-aa')
p.write_text(json.dumps(r,indent=2)+'\n')
PY
