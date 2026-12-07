# host: spark1
set -eu
r=/home/yunwei37/kprog-verify/atetframe357-diagnostic
mkdir -p "$r"
curl -fsS http://10.42.1.20:54357/diagnose.py -o "$r/diagnose.py" < /dev/null
setsid nohup python3 "$r/diagnose.py" > "$r/worker.log" 2>&1 < /dev/null &
echo $! > "$r/worker.pid"
cat "$r/worker.pid" < /dev/null
