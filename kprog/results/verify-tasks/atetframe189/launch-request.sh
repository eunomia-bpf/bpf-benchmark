# host: spark1
set -eu
r=/home/yunwei37/kprog-verify/atetframe181
mkdir -p "$r"
if [ -e "$r/driver.pid" ] || [ -e "$r/guest.log" ]; then
  echo existing_driver_or_capture
  exit 0
fi
curl -fsS --connect-timeout 15 --max-time 60 http://10.42.1.20:56889/diagnose.py -o "$r/diagnose.py" < /dev/null
setsid nohup python3 "$r/diagnose.py" > "$r/driver.log" 2>&1 < /dev/null &
pid=$!
printf '%s\n' "$pid" > "$r/driver.pid"
echo driver_pid "$pid"
