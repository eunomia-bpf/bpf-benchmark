# host: spark1
set -eu
mkdir -p /home/yunwei37/kprog-verify/atetframe85
curl -fsS http://10.42.1.21:19785/diagnose.py -o /home/yunwei37/kprog-verify/atetframe85/diagnose.py < /dev/null
setsid nohup python3 /home/yunwei37/kprog-verify/atetframe85/diagnose.py > /home/yunwei37/kprog-verify/atetframe85/launch.log 2>&1 < /dev/null &
echo $! > /home/yunwei37/kprog-verify/atetframe85/launch.pid
cat /home/yunwei37/kprog-verify/atetframe85/launch.pid < /dev/null
