# host: spark1
set -eu
p=/home/yunwei37/kprog-verify/arange143
mkdir -p "$p"
if test -e "$p/driver.pid" || test -e "$p/guest.log"; then echo 'Existing diagnostic evidence; no new launch'; exit 3; fi
curl -fsS http://10.42.1.20:19843/diagnose.py -o "$p/diagnose.py" < /dev/null
python3 -m py_compile "$p/diagnose.py" < /dev/null
setsid nohup python3 "$p/diagnose.py" > "$p/driver.log" 2>&1 < /dev/null &
echo $! > "$p/driver.pid"
cat "$p/driver.pid" < /dev/null
