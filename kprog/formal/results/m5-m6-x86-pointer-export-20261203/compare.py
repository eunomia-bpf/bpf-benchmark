from pathlib import Path
from collections import Counter
import subprocess,json
r=Path('/workspaces/kprog-raw/formal72'); rows=[x.split('\t') for x in (r/'requests-all.tsv').read_text().splitlines()];out=[]
for row in rows:
 key=row[0]+'-'+row[2];a=r/'before'/key/'trusted_x86.bpf.o';b=r/'after'/key/'trusted_x86.bpf.o'
 cmd=['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py',str(a),str(b)]
 p=subprocess.run(cmd,stdin=subprocess.DEVNULL,capture_output=True,text=True)
 out.append(dict(app=row[1],request=row[2],command=cmd,exit=p.returncode,stdout=p.stdout.strip(),stderr=p.stderr.strip()))
(r/'bsame.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
