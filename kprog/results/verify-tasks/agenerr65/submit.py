from pathlib import Path
R=Path('/workspaces/kprog-raw/agenerr65');port=(R/'port.txt').read_text().strip()
s=f"""# host: spark1
set -eu
D=/home/yunwei37/kprog-verify/agenerr65
curl -fsS http://10.42.1.21:{port}/load.py -o "$D/load.py" < /dev/null
setsid nohup python3 "$D/load.py" 1 > "$D/load-driver.log" 2>&1 < /dev/null &
echo $! > "$D/load-driver.pid"
cat "$D/load-driver.pid"
"""
Path('/workspaces/.agent-state/kprog-lanes/coordinator/spark-relay/req/agenerr65-4.sh').write_text(s)
