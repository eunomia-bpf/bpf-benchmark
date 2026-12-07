# host: spark1
set -eu
D=/home/yunwei37/kprog-verify/atetframe331
mkdir -p "$D"
curl -fsS http://10.42.1.20:55741/diagnose.py -o "$D/diagnose.py" < /dev/null
setsid nohup python3 "$D/diagnose.py" > "$D/diagnose.log" 2>&1 < /dev/null &
pid=$!
echo "$pid" > "$D/worker.pid"
echo diagnostic_pid=$pid
