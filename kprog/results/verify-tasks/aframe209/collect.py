from pathlib import Path
import runpy, subprocess, json
R=Path('/workspaces/kprog-raw/aframe204')
if not (R/'aframe204-000-result.tar.gz').exists():
    print('result archive pending; no claim or load attempted')
    raise SystemExit(3)
s=runpy.run_path(str(R/'stage.py'),run_name='aframe209_collect_only')
s['collect']()
for x in json.loads((R/'records.json').read_text()).values():
    print(x['request'],x['status'])
    if x.get('log'):
        subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vlog.py',x['log']],check=True,stdin=subprocess.DEVNULL)
