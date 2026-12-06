# host: spark1
set -eu
r=/home/yunwei37/kprog-verify/atetframe222
python3 - "$r" <<'PY'
from pathlib import Path
import json,sys
r=Path(sys.argv[1]);d=r/'ws/kprog-raw/atetframe222/diagnostic'
for name in ['worker.pid','guest.pid','worker.done','worker.error']:
 p=r/name
 if p.exists(): print(name,repr(p.read_text(errors='replace')[-1400:]))
for base,names in [(r,['worker.log','diagnostic-guest.log','atetframe222-001-result.tar.gz']),(d,['counter.ready','counter.done','trace-counts.json','instruction-trace.txt.gz','full-state.log','verify_guest.rc'])]:
 for name in names:
  p=base/name
  if p.exists(): print(str(p.relative_to(r)),p.stat().st_size)
PY
archive="$r/atetframe222-001-result.tar.gz"
if test -f "$archive"; then
  status=$(curl -sS --connect-timeout 10 --max-time 270 -o "$r/collection-atetframe224.txt" -w '%{http_code}' -X POST --data-binary "@$archive" http://10.42.1.20:20222/atetframe222-001-result.tar.gz < /dev/null)
  printf 'collection_http_status=%s\n' "$status"
  case "$status" in 200|409) ;; *) exit 5;; esac
fi
