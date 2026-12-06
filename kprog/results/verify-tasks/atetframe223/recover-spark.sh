# host: spark1
set -eu
r=/home/yunwei37/kprog-verify/atetframe222
mkdir -p "$r"
if test -f "$r/worker.pid" || test -f "$r/diagnostic-guest.log" || test -f "$r/baseline-input.tar.gz"; then
  echo 'Existing worker artifacts: inspect before starting collection'
  test ! -f "$r/worker.pid" || cat "$r/worker.pid" < /dev/null
  test ! -f "$r/worker.log" || tail -c 1500 "$r/worker.log" < /dev/null
  exit 4
fi
curl -fsS --connect-timeout 10 http://10.42.1.20:20222/load.py -o "$r/load-recovery-atetframe223.py" < /dev/null
python3 - "$r/load-recovery-atetframe223.py" <<'PY2'
from pathlib import Path
import sys
p=Path(sys.argv[1]);s=p.read_text();assert s.count("BASE='http://10.42.1.21:20222/'")==1
p.write_text(s.replace("BASE='http://10.42.1.21:20222/'", "BASE='http://10.42.1.20:20222/'"))
PY2
setsid nohup python3 "$r/load-recovery-atetframe223.py" > "$r/worker.log" 2>&1 < /dev/null &
echo $! > "$r/worker.pid"
cat "$r/worker.pid" < /dev/null
