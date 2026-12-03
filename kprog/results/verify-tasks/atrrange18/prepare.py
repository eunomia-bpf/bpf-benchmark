from pathlib import Path
import json,hashlib,tarfile
D=Path('/workspaces/kprog-raw/atrrange18'); O=D.with_name('atrrange14')
rows=[]
for l in (D.with_name('atrrange17')/'pending.tsv').read_text().splitlines():
 r=l.split('\t'); g=O/'gen'/(r[0]+'-'+r[2])/'gen.json'
 if r[2] in {'post-NKrkzP','post-OS7OZf'} and g.exists() and json.loads(g.read_text())['status']=='generated': rows.append(l)
(D/'ready.tsv').write_text('\n'.join(rows)+'\n')
(D/'pending.tsv').write_text('\n'.join(l for l in (D.with_name('atrrange17')/'pending.tsv').read_text().splitlines() if l not in rows)+'\n')
(D/'verify_guest.py').write_bytes((O/'verify_guest.py').read_bytes())
s=(O/'load.py').read_text().replace('atrrange14','atrrange18')
(D/'load.py').write_text(s)
files={D/'ready.tsv',D/'verify_guest.py',Path('/workspaces/kprog-raw/atrrange/bin/verify-b')}
for l in rows:
 r=l.split('\t'); key=r[0]+'-'+r[2];G=O/'gen'/key
 for p in r[4:6]:files.add(Path(p))
 for n in ['gen.json','artifacts.json','trusted_arm64.bpf.o','trusted_arm64.proof.o']:files.add(G/n)
 shape=Path('/workspaces/kprog-raw/verify-arm64-20261202/inner')/(key+'.json')
 if shape.exists():files.add(shape)
manifest=json.loads((O/'source.json').read_text());manifest['candidate_sha256']=hashlib.sha256((O/'candidate.patch').read_bytes()).hexdigest()
manifest['requests']=[l.split('\t')[2] for l in rows]
manifest['sha256']={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(files)}
(D/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
with tarfile.open(D/'atrrange18-ready-input.tar.gz','w:gz') as t:
 for p in sorted(files):t.add(p,arcname=str(p.relative_to('/workspaces')),recursive=False)
with tarfile.open(D/'transfer.tar.gz','w:gz') as t:
 for n in ['atrrange18-ready-input.tar.gz','load.py']:t.add(D/n,arcname=n)
print('PACKAGED',len(rows),len(files),manifest['requests'])
