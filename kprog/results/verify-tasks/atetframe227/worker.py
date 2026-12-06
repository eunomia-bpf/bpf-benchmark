from pathlib import Path
import runpy,traceback,tarfile,urllib.request
R=Path('/home/yunwei37/kprog-verify/atetframe227')
try:
 runpy.run_path(str(R/'diagnose.py'),run_name='__main__')
except Exception:
 (R/'worker.error').write_text(traceback.format_exc())
 p=R/'atetframe227-error-result.tar.gz'
 with tarfile.open(p,'w:gz') as t:
  for f in R.iterdir():
   if f.is_file() and f.suffix in ('.json','.log','.txt','.error'):t.add(f,arcname=f.name)
 req=urllib.request.Request('http://10.42.1.20:20227/'+p.name,data=p.read_bytes(),method='POST')
 urllib.request.urlopen(req,timeout=300).read()
 raise
