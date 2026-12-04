import sys,json,subprocess
from pathlib import Path
d=Path(sys.argv[1])
for p in (d/'verdicts').glob('*.json'):
 r=json.loads(p.read_text())
 if r.get('status') not in ('accepted','refused'):continue
 key=p.stem
 subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py','add',str(d/'gen'/key/'trusted_x86.bpf.o'),str(d/'contexts'/(key+'.json')),r['status'],str(p.with_suffix('.log.gz')),'xregress3'],check=True,stdin=subprocess.DEVNULL)
