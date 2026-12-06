# host: spark1
set -eu
p=/home/yunwei37/kprog-verify/arange142-load
if test -e "$p/worker.pid" || test -e "$p/arange142-001-guest.log" || test -e "$p/arange142-003-guest.log"; then
 echo "Existing driver evidence; no new launch"
 exit 3
fi
mkdir -p "$p"
curl -fsS http://10.42.1.20:19842/load.py -o "$p/load.py" < /dev/null
python3 -m py_compile "$p/load.py" < /dev/null
setsid nohup python3 "$p/load.py" 1 > "$p/worker.log" 2>&1 < /dev/null &
echo $! > "$p/worker.pid"
cat "$p/worker.pid" < /dev/null
