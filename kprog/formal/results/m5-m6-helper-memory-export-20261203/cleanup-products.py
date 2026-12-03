from pathlib import Path
import json,hashlib
f=Path('/workspaces/repository/kprog/formal/build');d=Path('/workspaces/kprog-raw/formal73')
names=['x86_pointer_baseline73.o','x86_helpers_baseline73.o','test_x86_helpers_baseline73','x86_pointer_after73.o','x86_helpers_after73.o','test_x86_helpers_after73','x86_pointer_memory73.o','x86_memory_memory73.o','test_x86_memory73','test_x86_inline73']
ps=[f/n for n in names]+[Path('/var/tmp/kprog-tmp/formal73/memory.i')]
rows=[]
for p in ps:
 if p.exists():
  rows.append(dict(path=str(p),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()));p.unlink()
(d/'removed-compiler-products.json').write_text(json.dumps(rows,indent=2)+'\n');print('removed compiler products',len(rows),'bytes',sum(x['bytes'] for x in rows))
