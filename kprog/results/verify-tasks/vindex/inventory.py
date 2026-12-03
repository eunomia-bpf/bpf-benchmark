import os,json,time,collections
from pathlib import Path
out=[];start=time.time()
roots=[Path('/workspaces/kprog-raw')]+list(Path('/workspaces/repository/kprog/results').glob('verify-*'))
for root in roots:
 for base,dirs,files in os.walk(root):
  dirs[:]=[d for d in dirs if d not in ('.git','src','source','build','cache','scratch','tmp','root','ws','node_modules','vindex') and not d.startswith('build-')]
  for f in files:
   if f.endswith(('.json','.tsv','.tar.gz','.sh','.py')) or f=='verify-b':
    p=Path(base)/f
    try:st=p.stat()
    except FileNotFoundError:continue
    out.append([str(p),st.st_size,st.st_mtime])
Path('/workspaces/kprog-raw/vindex/inventory.json').write_text(json.dumps(out))
print(len(out),'files',round(time.time()-start,1),'seconds',flush=True)
print(collections.Counter(Path(p).suffix for p,s,t in out),flush=True)
