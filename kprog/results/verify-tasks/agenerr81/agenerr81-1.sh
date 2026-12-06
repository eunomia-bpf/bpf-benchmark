# host: spark1
set -eu
D=/home/yunwei37/kprog-verify/agenerr81
mkdir -p "$D"
curl -fsS http://10.42.1.21:19881/diagnose.py -o "$D/diagnose.py" < /dev/null
setsid nohup python3 "$D/diagnose.py" > "$D/diagnose.log" 2>&1 < /dev/null &
echo $! > "$D/diagnose.pid"
cat "$D/diagnose.pid"
