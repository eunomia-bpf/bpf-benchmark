# host: spark1
set -euo pipefail
D=/home/yunwei37/kprog-verify/aframe322-000
mkdir -p "$D"
curl -fsS http://10.42.1.20:41922/load.py -o "$D/load.py" < /dev/null
setsid nohup python3 "$D/load.py" 1 > "$D/worker.log" 2>&1 < /dev/null &
echo $!
