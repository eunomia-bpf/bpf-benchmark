# host: spark1
#!/bin/bash
set -eu
R=/home/yunwei37/kprog-verify/arange155
mkdir -p "$R"
curl -fsS http://10.42.1.20:19855/recover.py -o "$R/recover.py" < /dev/null
setsid nohup python3 "$R/recover.py" > "$R/recovery.log" 2>&1 < /dev/null &
echo $! > "$R/recovery.pid"
cat "$R/recovery.pid" < /dev/null
