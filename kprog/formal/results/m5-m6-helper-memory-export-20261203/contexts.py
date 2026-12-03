from pathlib import Path
import json,re
p=Path('/var/tmp/kprog-tmp/formal73/memory.i');t=p.read_text();rows=[]
for m in re.finditer(r'\(\s*\{',t):
 line=t.count('\n',0,m.start())+1
 rows.append(dict(line=line,column=m.start()-t.rfind('\n',0,m.start()),context=t[max(0,m.start()-160):m.start()+360]))
Path('/workspaces/kprog-raw/formal73/memory-statement-expressions.json').write_text(json.dumps(rows,indent=2)+'\n')
print('statement expressions',len(rows));print(json.dumps(rows[:5],indent=2))
