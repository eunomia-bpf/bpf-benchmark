from pathlib import Path
import tarfile,time,subprocess,os
R=Path('/workspaces/kprog-raw/aframe185');a=R/'aframe180-006-result.tar.gz';deadline=time.time()+1800
while not a.exists():
 if time.time()>deadline:raise TimeoutError('diagnostic archive remains pending; inspect relay and Spark worker before continuation')
 time.sleep(5)
d=R/'diagnostic';d.mkdir(exist_ok=True)
with tarfile.open(a) as t:
 for m in t.getmembers():
  assert m.isfile() and Path(m.name).name==m.name,m.name
  p=d/m.name
  with t.extractfile(m) as f,p.open('xb') as g:
   import shutil;shutil.copyfileobj(f,g)
subprocess.run(['python3',str(R/'analyze_capture.py')],check=True,stdin=subprocess.DEVNULL)
(R/'collection.done').write_text('complete\n')
