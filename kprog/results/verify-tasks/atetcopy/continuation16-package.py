from pathlib import Path
import json,tarfile,hashlib,subprocess
R=Path('/workspaces/kprog-raw/atetcopy/continuation16')
repo=Path('/var/tmp/kprog-worktrees/kprog-atetcopy16')
rows=R.joinpath('requests.tsv').read_text().splitlines()
files={repo/'kprog/verify/verify_guest.py',Path('/workspaces/kprog-raw/verify-arm64-20261202/bin/verify-b')}
selected=[];ident=[]
for line in rows:
 r=line.split('\t');k=r[0]+'-'+r[2]
 sources=[p/k for p in (R/'gen',) if (p/k/'gen.json').exists() and json.loads((p/k/'gen.json').read_text())['status']=='generated']
 if not sources:continue
 assert len(sources)==1
 source=sources[0]
 target=R/'load-gen'/k;target.mkdir(parents=True,exist_ok=True)
 for n in ('gen.json','artifacts.json'):
  (target/n).write_bytes((source/n).read_bytes());files.add(target/n)
 for n in ('trusted_arm64.bpf.o','trusted_arm64.proof.o'):files.add(source/n)
 files.update([Path(r[4]),Path(r[5])])
 inner=Path('/workspaces/kprog-raw/verify-arm64-20261202/inner')/(k+'.json')
 if inner.exists():files.add(inner)
 ident.append(dict(request=r[2],source=str(source),B_sha256=hashlib.sha256((source/'trusted_arm64.bpf.o').read_bytes()).hexdigest()))
 selected.append(line)
assert selected,'nothing generated yet'
(R/'load-requests.tsv').write_text('\n'.join(selected)+'\n');files.add(R/'load-requests.tsv')
with tarfile.open(R/'input.tar.gz','w:gz') as t:
 for p in sorted(files):
  arc='repository/kprog/verify/verify_guest.py' if p==repo/'kprog/verify/verify_guest.py' else str(p.relative_to('/workspaces'))
  t.add(p,arcname=arc,recursive=False)
(R/'input-identities.json').write_text(json.dumps(ident,indent=2)+'\n')
print('packaged',len(selected),'bytes',(R/'input.tar.gz').stat().st_size)
