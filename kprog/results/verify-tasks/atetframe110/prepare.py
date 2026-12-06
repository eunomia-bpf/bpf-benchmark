from pathlib import Path
import json,hashlib,tarfile,io,subprocess
R=Path('/workspaces/kprog-raw/atetframe110');W=Path('/var/tmp/kprog-worktrees/kprog-atetframe110');phase='atetframe110-001'
assert (R/'claim.rc').read_text().strip()=='1'
row=(R/'requests.tsv').read_text().splitlines()[0].split('\t');key=row[0]+'-'+row[2];G=Path('/workspaces/kprog-raw/atetframe110/gen')/key
files={}
def add(p,name=None):
 p=Path(p);files[name or str(p.relative_to('/workspaces'))]=(p.read_bytes(),0o755 if p.name=='verify-b' else 0o644)
for n in ['gen.json','artifacts.json','trusted_arm64.bpf.o','trusted_arm64.proof.o']:add(G/n)
for p in row[4:6]:add(p)
add(Path('/workspaces/kprog-raw/verify-arm64-20261202/inner')/(key+'.json'))
req=R/(phase+'.tsv');req.write_text((R/'requests.tsv').read_text());add(req)
add(W/'kprog/verify/verify_guest.py', 'repository/kprog/verify/verify_guest.py');add('/workspaces/kprog-raw/verify-arm64-20261202/bin/verify-b')
blob=subprocess.check_output(['git','-C',str(W),'show',R.joinpath('candidate-commit.txt').read_text().strip()+':kprog/verify/verify_guest.py']);assert blob==(W/'kprog/verify/verify_guest.py').read_bytes()
ident=dict(phase=phase,keys=[key],source_commit=subprocess.check_output(['git','-C',str(W),'rev-parse',R.joinpath('candidate-commit.txt').read_text().strip()]).decode().strip(),verify_commit=subprocess.check_output(['git','-C',str(W),'log','-1','--format=%H',R.joinpath('candidate-commit.txt').read_text().strip(),'--','kprog/verify']).decode().strip(),files={n:hashlib.sha256(d).hexdigest() for n,(d,m) in files.items()})
ip=R/(phase+'-identity.json');ip.write_text(json.dumps(ident,indent=2)+'\n');add(ip)
with tarfile.open(R/(phase+'-input.tar.gz'),'w:gz') as t:
 for name,(data,mode) in files.items():
  m=tarfile.TarInfo(name);m.size=len(data);m.mode=mode;t.addfile(m,io.BytesIO(data))
(R/'jobs.json').write_text(json.dumps([dict(phase=phase,keys=[key],host=1)]));(R/'schedule.done').write_text('complete\n')
