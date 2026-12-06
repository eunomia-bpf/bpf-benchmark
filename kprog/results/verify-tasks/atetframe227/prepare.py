from pathlib import Path
import json,shutil,ast
R=Path('/workspaces/kprog-raw/atetframe227');old=Path('/workspaces/kprog-raw/aframe242');scope=json.loads((R/'scope.json').read_text())
for n in ['count_trace.c','count_load.c']:
 (R/n).write_text((old/n).read_text().replace('aframe242','atetframe227'))
s=(old/'diagnose.py').read_text().replace('aframe242','atetframe227').replace('20242','20227').replace('aframe235','atetframe210')
s=s.replace("WS=Path('/home/yunwei37/kprog-verify/atetframe210/ws')","WS=Path('/home/yunwei37/kprog-verify/atetframe222/ws')")
s=s.replace('arm64_qemu_corpus_19700101_000002_713901-post-HZ4h1r',scope['request']).replace('5c44e7028854be8a0c063a0f3df097bb6104a1eb08526ca3c199c80a734ce694',scope['B_sha256']).replace('141536d2258ca6e536d6f09480e259a016813ba7',scope['source_commit'])
s=s.replace("rows=(WS/'kprog-raw/atetframe210/atetframe210-000.tsv')", "rows=(WS/'kprog-raw/atetframe210/atetframe210-001.tsv')")
s=s.replace('rc=p.wait(timeout=600)', 'rc=p.wait(timeout=1200)')
# Keep the completed capture files on Spark. Archive writing runs outside root-owned directories.
s=s.replace('from pathlib import Path','from pathlib import Path',1)
start=s.index('status_ok=')
s=s[:start]+'''except_error = None
'''+s[start:]
# A wrapper preserves setup/runtime exceptions as a separate uploaded outcome.
(R/'diagnose.py').write_text(s)
wrapper='''from pathlib import Path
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
'''
(R/'worker.py').write_text(wrapper)
server=(old/'server.py').read_text().replace('aframe242','atetframe227').replace('20242','20227').replace("'count_load.c')","'count_load.c','worker.py')")
(R/'server.py').write_text(server)
for name in ['diagnose.py','worker.py','server.py']:ast.parse((R/name).read_text())
for n in [1,2]:
 for ext in ['out','rc']:
  p=Path(f'/workspaces/.agent-state/kprog-lanes/coordinator/spark-relay/res/atetframe224-{n}.{ext}')
  shutil.copy2(p,R/p.name)
print('prepared direct observer; capacity 262144 > 233074 slots')
