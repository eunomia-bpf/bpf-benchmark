# host: spark1
set -eu
mkdir -p /home/yunwei37/kprog-verify/arange115
curl -fsS http://10.42.1.21:19715/diagnose.py -o /home/yunwei37/kprog-verify/arange115/diagnose.py < /dev/null
python3 -m py_compile /home/yunwei37/kprog-verify/arange115/diagnose.py < /dev/null
setsid nohup python3 /home/yunwei37/kprog-verify/arange115/diagnose.py > /home/yunwei37/kprog-verify/arange115/driver.log 2>&1 < /dev/null &
echo "diagnostic_driver_pid=$!"
