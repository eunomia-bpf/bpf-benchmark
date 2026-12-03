import pathlib,tarfile,json,hashlib,subprocess
D=pathlib.Path('/workspaces/kprog-raw/abblabels'); W=pathlib.Path('/workspaces')
rows=[x for x in pathlib.Path('/workspaces/kprog-raw/amircrash/requests4.tsv').read_text().splitlines() if x.split('\t')[2] in ('post-1Pr8DN','post-5sOQk2')]
(D/'requests.tsv').write_text('\n'.join(rows)+'\n')
files=[D/'requests.tsv',W/'repository/kprog/verify/verify_guest.py',W/'kprog-raw/verify-arm64-20261202/bin/verify-b']
records=[]
for line in rows:
 r=line.split('\t'); key=r[0]+'-'+r[2];g=W/'kprog-raw/amircrash/gen-candidate4'/key
 files.extend([pathlib.Path(r[4]),pathlib.Path(r[5])]);files.extend(g/x for x in ['gen.json','artifacts.json','trusted_arm64.bpf.o','trusted_arm64.proof.o'])
 inner=W/'kprog-raw/verify-arm64-20261202/inner'/(key+'.json')
 if inner.exists():files.append(inner)
 records.append(dict(request=r[2],app=r[1],generation=json.loads((g/'gen.json').read_text())))
with tarfile.open(D/'input.tar.gz','w:gz') as t:
 for f in files:t.add(f,arcname=str(f.relative_to(W)),recursive=False)
identity={'verify_commit':subprocess.check_output(['git','log','-1','--format=%H','--','kprog/verify'],text=True).strip(),'input_sha256':hashlib.sha256((D/'input.tar.gz').read_bytes()).hexdigest(),'records':records,'files_sha256':{str(f):hashlib.sha256(f.read_bytes()).hexdigest() for f in files}}
(D/'input-identity.json').write_text(json.dumps(identity,indent=2)+'\n')
print('packaged',len(files),'files', (D/'input.tar.gz').stat().st_size,'bytes')
