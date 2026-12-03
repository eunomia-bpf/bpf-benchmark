from pathlib import Path
import sys,tarfile,shutil,json,collections,subprocess
R=Path('/workspaces/kprog-raw/acensus15');OLD=R.parent/'acensus2';V=R/'verdicts';V.mkdir(exist_ok=True)
for phase in sys.argv[1:]:
 src=OLD/(phase+'-result.tar.gz');dst=R/src.name;shutil.copyfile(src,dst)
 with tarfile.open(dst) as t:
  for m in t.getmembers():
   if not m.isfile() or Path(m.name).name!=m.name:raise ValueError(m.name)
   p=V/m.name;b=t.extractfile(m).read()
   if p.exists() and p.read_bytes()!=b:raise ValueError('changed retained evidence '+str(p))
   p.write_bytes(b)
vs=[json.loads(p.read_text()) for p in V.glob('arm64*.json')];print('fresh',len(vs),collections.Counter(x['status'] for x in vs))
print(subprocess.check_output(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vlog.py',*map(str,sorted(V.glob('*.log.gz')))],text=True,stdin=subprocess.DEVNULL))
