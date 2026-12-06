# host: spark1
set -eu
D=/home/yunwei37/kprog-verify/atetframe179
OLD=/home/yunwei37/kprog-verify/atetframe177
if test -e "$OLD/worker.pid" || test -e "$OLD/guest.pid" || test -e "$OLD/atetframe177-001-result.tar.gz"; then
  echo 'Previous worker artifacts present; preserve them and inspect before load.'
  exit 4
fi
install -d "$D"
test ! -e "$D/worker.pid"
curl -fsS http://10.42.1.19:56479/load.py -o "$D/load.py"
setsid nohup python3 "$D/load.py" 1 > "$D/worker.log" 2>&1 < /dev/null &
echo $! > "$D/worker.pid"
cat "$D/worker.pid" < /dev/null
