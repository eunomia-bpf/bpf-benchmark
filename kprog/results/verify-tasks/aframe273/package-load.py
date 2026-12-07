import json,hashlib,tarfile,io
from pathlib import Path
R=Path('/workspaces/kprog-raw/aframe273');W=Path('/var/tmp/kprog-worktrees/kprog-aframe273');decision=json.loads((R/'load-decision.json').read_text());assert decision['claim_rc']==1,'only reserved permits a load'
key=decision['request'];row=Path('/workspaces/kprog-raw/aframe267/requests.tsv').read_text().strip().split('\t');phase='aframe273-000';files={}
def add(path):
 p=Path(path);files[str(p.relative_to('/workspaces'))]=(p.read_bytes(),0o755 if p.name=='verify-b' else 0o644)
for name in ('gen.json','artifacts.json','trusted_arm64.bpf.o','trusted_arm64.proof.o'):add(R/'generated-current'/key/name)
for name in row[4:6]:add(name)
add(R/'inner'/(key+'.json'));req=R/(phase+'.tsv');req.write_text('\t'.join(row)+'\n');add(req);binary=Path('/workspaces/kprog-raw/verify-arm64-20261202/bin/verify-b');add(binary)
files['repository/kprog/verify/verify_guest.py']=((W/'kprog/verify/verify_guest.py').read_bytes(),0o644)
ident=dict(phase=phase,keys=[key],source_commit=decision['source_commit'],verify_commit=decision['verify_commit'],files={n:hashlib.sha256(data).hexdigest() for n,(data,mode) in files.items()});ip=R/(phase+'-identity.json');ip.write_text(json.dumps(ident,indent=2));add(ip)
with tarfile.open(R/(phase+'-input.tar.gz'),'x:gz') as tar:
 for name,(data,mode) in files.items():
  member=tarfile.TarInfo(name);member.size=len(data);member.mode=mode;tar.addfile(member,io.BytesIO(data))
(R/'jobs.json').write_text(json.dumps([dict(phase=phase,keys=[key],host=1)]));(R/'schedule.done').write_text('one request scheduled\n');print('packaged reserved B for one 16 GiB guest load')
