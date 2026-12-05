#!/bin/bash
set -u
cd /var/tmp/kprog-worktrees/kprog-copyhelper84 || exit 1
raw=/workspaces/kprog-raw/copyhelper84
date -u +%FT%TZ > "$raw/start.utc"
(ulimit -v 6291456; exec taskset -c 14-16 python3 kprog/verify/gen.py "$raw/requests.tsv" "$raw/gen-x86" /var/tmp/kprog-tmp/copyhelper84/generation 1) > "$raw/generation.log" 2>&1 < /dev/null &
generation_pid=$!
printf '%s\n' "$generation_pid" > "$raw/generation.pid"
wait "$generation_pid"
status=$?
printf '%s\n' "$status" > "$raw/generation.exit"
if [ "$status" = 0 ]; then
  python3 "$raw/load_ready.py" requests-0.tsv
  first_status=$?
  printf '%s\n' "$first_status" > "$raw/load0.exit"
  if [ "$first_status" = 0 ]; then
    python3 "$raw/load_ready.py" requests-1.tsv
    printf '%s\n' "$?" > "$raw/load1.exit"
  fi
fi
python3 - <<'PY'
from pathlib import Path
import json
r=Path('/workspaces/kprog-raw/copyhelper84')
data=dict(generation_exit=int((r/'generation.exit').read_text()),generated=[],load_results=[],decisions=[])
for p in sorted((r/'gen-x86').glob('*/gen.json')):
 g=json.loads(p.read_text());data['generated'].append({k:g.get(k) for k in ['post','status','source_commit','source_commit_end','source_diff','source_diff_end','seconds','error']})
for p in sorted(r.glob('loads-*.results.json')):data['load_results']+=json.loads(p.read_text())
for p in sorted(r.glob('load-decisions-*.json')):
 for d in json.loads(p.read_text()):
  if 'record' in d:
   try:d['indexed_verdict']=json.loads(d.pop('record')).get('verdict')
   except (ValueError,TypeError):pass
  data['decisions'].append(d)
(r/'completion.json').write_text(json.dumps(data,indent=2)+'\n')
print(json.dumps(data))
PY
date -u +%FT%TZ > "$raw/end.utc"
