from pathlib import Path
import shutil,time,json
root=Path('/var/tmp/kprog-tmp/atetframe77/gen')
out=Path('/var/tmp/kprog-tmp/atetframe77/captured');out.mkdir(exist_ok=True)
seen={};saved={}
while not Path('/workspaces/kprog-raw/atetframe77/generate.rc').exists():
 for p in root.glob('*/cache/.build-*/generated/*.mir'):
  try:
   st=p.stat();key=(st.st_size,st.st_mtime_ns)
   if seen.get(p)==key and saved.get(p)!=key:
    shutil.copyfile(p,out/p.name);saved[p]=key
    Path('/workspaces/kprog-raw/atetframe77/mir-capture.json').write_text(json.dumps({str(k):v for k,v in saved.items()}))
   seen[p]=key
  except FileNotFoundError:pass
 time.sleep(1)
