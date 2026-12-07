# host: spark1
set -eu
mkdir -p /home/yunwei37/kprog-verify/agenerr182
curl -fsS http://10.42.1.20:34077/diagnose.py -o /home/yunwei37/kprog-verify/agenerr182/diagnose.py < /dev/null
setsid nohup python3 /home/yunwei37/kprog-verify/agenerr182/diagnose.py > /home/yunwei37/kprog-verify/agenerr182/diagnose.log 2>&1 < /dev/null &
echo $!
