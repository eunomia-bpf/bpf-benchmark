# host: spark1
#!/bin/bash
set -eu
cd /home/yunwei37/kprog-verify/arange115
curl -fsS http://10.42.1.21:19715/recover.py -o recover.py < /dev/null
setsid nohup python3 recover.py > recovery.log 2>&1 < /dev/null &
echo recovery_pid=$!
