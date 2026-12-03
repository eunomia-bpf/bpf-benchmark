from pathlib import Path
import json,tarfile,sys
R=Path('/workspaces/kprog-raw/atrlimit14');W=Path('/var/tmp/kprog-worktrees/kprog-atrlimit14')
phase,req,gen=sys.argv[1:4]; req=Path(req)
rows=[l.split('\t') for l in req.read_text().splitlines()]
files={req,R/'load.py',W/'kprog/verify/verify_guest.py',Path('/workspaces/kprog-raw/verify-arm64-20261202/bin/verify-b')}
for r in rows:
 k=r[0]+'-'+r[2];g=R/gen/k
 d=json.loads((g/'gen.json').read_text());assert d['status']=='generated',d
 files.update((Path(r[4]),Path(r[5])))
 files.update(g.iterdir())
 inner=Path('/workspaces/kprog-raw/verify-arm64-20261202/inner')/(k+'.json')
 if inner.is_file():files.add(inner)
with tarfile.open(R/(phase+'-input.tar.gz'),'w:gz') as t:
 for p in sorted(files):
  if not p.is_file():continue
  name='repository/kprog/verify/verify_guest.py' if p==W/'kprog/verify/verify_guest.py' else str(p.relative_to('/workspaces'))
  t.add(p,arcname=name,recursive=False)
print(phase,'rows',len(rows),'bytes',(R/(phase+'-input.tar.gz')).stat().st_size)
