# host: spark1
set -eu
D=/home/yunwei37/kprog-verify/atetframe257
install -d "$D"
curl -fsS http://10.42.1.20:47257/load.py -o "$D/load.py" < /dev/null
setsid nohup python3 "$D/load.py" 1 > "$D/worker.log" 2>&1 < /dev/null &
echo $! > "$D/worker.pid"
cat "$D/worker.pid" < /dev/null
