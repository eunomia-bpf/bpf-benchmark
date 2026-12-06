# host: spark1
set -eu
D=/home/yunwei37/kprog-verify/arange138-load
if [ ! -d "$D" ]; then echo 'driver-directory-absent'; exit 0; fi
if [ -f "$D/worker.pid" ]; then ps -p "$(cat "$D/worker.pid" < /dev/null)" -o pid,stat,etime,args < /dev/null || true; fi
if [ -f "$D/worker.log" ]; then tail -c 4000 "$D/worker.log" < /dev/null; fi
for phase in arange138-001 arange138-003; do
  for suffix in result.tar.gz guest.log uploaded; do
    f="$D/$phase-$suffix"
    if [ -f "$f" ]; then stat -c '%n %s bytes' "$f" < /dev/null; fi
  done
done
