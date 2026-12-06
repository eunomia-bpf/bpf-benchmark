# host: spark1
set -eu
D=/home/yunwei37/kprog-verify/atetframe227
mkdir -p "$D"
test ! -f "$D/guest.log"
curl -fsS http://10.42.1.20:20227/diagnose.py -o "$D/diagnose.py" < /dev/null
curl -fsS http://10.42.1.20:20227/worker.py -o "$D/worker.py" < /dev/null
setsid nohup python3 "$D/worker.py" > "$D/worker.log" 2>&1 < /dev/null &
echo $! > "$D/worker.pid"
cat "$D/worker.pid" < /dev/null
