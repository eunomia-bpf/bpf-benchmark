# host: spark1
D=/home/yunwei37/kprog-verify/agenerr81
cat "$D/diagnose.pid"
ps -o pid,etime,stat,args -p "$(cat "$D/diagnose.pid")" < /dev/null
python3 - <<'PY2'
from pathlib import Path
p=Path('/home/yunwei37/kprog-verify/agenerr81')
print('archive', (p/'agenerr81-diagnostic-result.tar.gz').exists(), 'uploaded', (p/'done').exists())
print((p/'diagnose.log').read_text()[-1200:])
PY2
