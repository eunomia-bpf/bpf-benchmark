from pathlib import Path
import json,hashlib,tarfile,subprocess
D=Path('/workspaces/kprog-raw/atrrange19'); W=Path('/var/tmp/kprog-worktrees/kprog-atrrange19')
(D/'verify_guest.py').write_bytes((W/'kprog/verify/verify_guest.py').read_bytes())
(D/'load.py').write_text((D.with_name('atrrange18')/'load.py').read_text().replace('atrrange18','atrrange19'))
files={D/'ready.tsv',D/'verify_guest.py',Path('/workspaces/kprog-raw/atrrange/bin/verify-b')}
for line in (D/'ready.tsv').read_text().splitlines():
 r=line.split('\t'); key=r[0]+'-'+r[2]; G=D/'gen'/key
 files.update(Path(p) for p in r[4:6])
 files.update(G/n for n in ['gen.json','artifacts.json','trusted_arm64.bpf.o','trusted_arm64.proof.o'])
 shape=Path('/workspaces/kprog-raw/verify-arm64-20261202/inner')/(key+'.json')
 if shape.exists():files.add(shape)
manifest={'source_commit':(D/'source-commit.txt').read_text().strip(),'verification_commit':(D/'verification-commit.txt').read_text().strip(),'candidate_sha256':hashlib.sha256((D/'candidate.patch').read_bytes()).hexdigest(),'sha256':{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(files)}}
(D/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
with tarfile.open(D/'atrrange19-ready-input.tar.gz','w:gz') as t:
 for p in sorted(files):t.add(p,arcname=str(p.relative_to('/workspaces')),recursive=False)
with tarfile.open(D/'transfer.tar.gz','w:gz') as t:
 for n in ['atrrange19-ready-input.tar.gz','load.py']:t.add(D/n,arcname=n)
print('PACKAGED',len(files),manifest['source_commit'],manifest['verification_commit'])
