from pathlib import Path
import json,shutil,subprocess
P=Path('/workspaces/kprog-raw/xcensus14');R=Path('/workspaces/kprog-raw/xcensus16');W=Path('/var/tmp/kprog-worktrees/kprog-xcensus16')
for fn in ['enrich.py','refresh.py','load-new.py','vindex_gate.py']:
 s=(P/fn).read_text().replace(str(P),str(R))
 if fn=='refresh.py':s=s.replace("(OLD/'gen',R/'gen')","(OLD/'gen',Path('/workspaces/kprog-raw/xcensus14/gen'),R/'gen')")
 if fn=='vindex_gate.py':s=s.replace("'xcensus15'","'xcensus16'")
 (R/fn).write_text(s)
for fn in ['digest-cache.json','baseline.json']:
 shutil.copyfile(P/fn,R/fn)
for fn in ['load-attempts.jsonl','vindex-retained.jsonl']:(R/fn).touch()
(R/'source-commit.txt').write_text(subprocess.check_output(['git','-C',str(W),'rev-parse','HEAD'],text=True))
(R/'refresh-index.py').write_text('''from pathlib import Path
import subprocess,json
P=Path('/workspaces/kprog-raw/xcensus14');R=Path('/workspaces/kprog-raw/xcensus16')
subprocess.run(['python3',str(P/'refresh-index.py')],stdin=subprocess.DEVNULL,check=True)
a=json.loads((P/'retained-index.json').read_text())
# Read each completed first load from its recorded generation directory.
for p in R.glob('load-tools-*.json'):
 d=json.loads(p.read_text());vd=Path(d['verdict_dir'])
 for v in vd.glob('*.json'):
  obj=Path(d['generation_dir'])/v.stem/'trusted_x86.bpf.o';g=json.loads((obj.parent/'gen.json').read_text());vr=json.loads(v.read_text())
  if vr['status'] not in ('accepted','refused'):continue
  a.append(dict(post=g['post'],key=v.stem,object=str(obj),gen_json=str(obj.parent/'gen.json'),loader_json=str(v),verifier_log=str(v.with_suffix('.log.gz')),status=vr['status'],verify_commit=d['verify_commit'],receipt=str(R),mtime=max(v.stat().st_mtime,(obj.parent/'gen.json').stat().st_mtime),source_commit=g['source_commit']))
(R/'retained-index.json').write_text(json.dumps(a,indent=2))
for fn in ('enrich.py','refresh.py'):subprocess.run(['python3',str(R/fn)],stdin=subprocess.DEVNULL,check=True)
''')
# Wait for in-flight requests, remove only migration sentinels, then issue first loads.
(R/'continue.sh').write_text('''#!/bin/bash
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
(R/'requests.tsv').write_text(''.join(row+'\n' for row in remaining))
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
bash /workspaces/.agent-state/kprog-lanes/coordinator/wt.sh drop xcensus14 > "$R/predecessor-worktree-cleanup.log" 2>&1
''')
print('prepared',R)
