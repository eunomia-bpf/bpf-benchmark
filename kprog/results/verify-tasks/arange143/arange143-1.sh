# host: spark1
set -eu
p=/home/yunwei37/kprog-verify/arange142-load
if test -d "$p"; then
  if test -f "$p/worker.pid"; then cat "$p/worker.pid" < /dev/null; fi
  if test -f "$p/worker.log"; then tail -c 2500 "$p/worker.log" < /dev/null; fi
  python3 -c 'from pathlib import Path; p=Path("/home/yunwei37/kprog-verify/arange142-load"); print("files", [q.name for q in p.iterdir()][:15])' < /dev/null
else
  echo "arange142 Spark1 driver directory absent"
fi
