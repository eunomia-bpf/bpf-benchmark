# host: spark1
set -eu
D=/home/yunwei37/kprog-verify/atetframe45
mkdir -p "$D"
curl -fsS http://10.42.1.21:19443/load.py -o "$D/load.py" < /dev/null
setsid nohup python3 "$D/load.py" 1 > "$D/worker.log" 2>&1 < /dev/null &
echo $! > "$D/worker.pid"
cat "$D/worker.pid"
