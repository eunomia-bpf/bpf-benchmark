# host: spark1
set -e
r=/home/yunwei37/kprog-verify/aframe115-diagnostic
mkdir -p "$r/ws"
curl -fsS http://10.42.1.21:19615/batch-113.tar.gz -o "$r/batch-113.tar.gz" < /dev/null
tar -xzpf "$r/batch-113.tar.gz" -C "$r/ws" < /dev/null
curl -fsS http://10.42.1.21:19615/diagnose.py -o "$r/diagnose.py" < /dev/null
setsid nohup python3 "$r/diagnose.py" > "$r/driver.log" 2>&1 < /dev/null &
echo $! > "$r/driver.pid"
cat "$r/driver.pid" < /dev/null
