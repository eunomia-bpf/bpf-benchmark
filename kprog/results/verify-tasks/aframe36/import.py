import json,subprocess,sys
from pathlib import Path
R=Path('/workspaces/kprog-raw/aframe36');batch=sys.argv[1];p=R/(batch+'-manifest.json');rows=json.loads(p.read_text())
for key,r in rows.items():
 if r['kind']!='new-B':continue
 log=R/'verdicts'/batch/(key+'.log.gz');result=json.loads(log.with_suffix('').with_suffix('.json').read_text());verdict=result['status'];assert verdict in ['accepted','refused'],result
 subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py','add',r['B_object'],r['context'],verdict,str(log),'aframe36'],check=True,stdin=subprocess.DEVNULL)
 r.update(verdict=verdict,result_log=str(log));print(r['request'],verdict,flush=True)
p.write_text(json.dumps(rows,indent=2)+'\n')
if batch=='batch-001':
 p=R/'recovered-manifest.json';full=json.loads(p.read_text());full.update(rows);p.write_text(json.dumps(full,indent=2)+'\n')
