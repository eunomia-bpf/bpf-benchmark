import sys,json,subprocess
from pathlib import Path
d=Path(sys.argv[1]);records=[]
for p in (d/'verdicts').glob('*.json'):
 r=json.loads(p.read_text())
 if r.get('status') not in ('accepted','refused'):continue
 key=p.stem
 call=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py','add',str(d/'gen'/key/'trusted_x86.bpf.o'),str(d/'contexts'/(key+'.json')),r['status'],str(p.with_suffix('.log.gz')),'xregress4'],check=True,stdin=subprocess.DEVNULL,capture_output=True,text=True)
 records.append(json.loads(call.stdout));print(key,r['status'],flush=True)
(d/'index-added.json').write_text(json.dumps(records,indent=2))
