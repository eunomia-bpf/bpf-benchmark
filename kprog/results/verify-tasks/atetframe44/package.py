from pathlib import Path
import json,hashlib,tarfile,io,shutil,subprocess
R=Path('/workspaces/kprog-raw/atetframe44');W=Path('/var/tmp/kprog-worktrees/kprog-atetframe44');phase='atetframe44-001'
rows=[l.split('\t') for l in (R/'load-requests.tsv').read_text().splitlines()];assert rows
files={}
def add(p,name=None):
 p=Path(p);files[name or str(p.relative_to('/workspaces'))]=(p.read_bytes(),0o755 if p.name=='verify-b' else 0o644)
for row in rows:
 key=row[0]+'-'+row[2];d=R/'ext/gen'/key;a=json.loads((d/'artifacts.json').read_text());proof=d/'trusted_arm64.proof.o';shutil.copyfile(a['native_proof_object'],proof) if Path(a['native_proof_object'])!=proof else None;a['native_proof_object']=str(proof);(d/'artifacts.json').write_text(json.dumps(a))
 for n in ['gen.json','artifacts.json','trusted_arm64.bpf.o','trusted_arm64.proof.o']:add(d/n)
 for n in row[4:6]:add(n)
 add(R/'ext/inner'/(key+'.json'),'kprog-raw/verify-arm64-20261202/inner/'+key+'.json')
req=R/(phase+'.tsv');req.write_bytes((R/'load-requests.tsv').read_bytes());add(req)
add(W/'kprog/verify/verify_guest.py','repository/kprog/verify/verify_guest.py');add('/workspaces/kprog-raw/verify-arm64-20261202/bin/verify-b')
keys=[r[0]+'-'+r[2] for r in rows]
ident=dict(phase=phase,keys=keys,source_commit=subprocess.check_output(['git','-C',str(W),'rev-parse','HEAD']).decode().strip(),verify_commit=subprocess.check_output(['git','-C',str(W),'log','-1','--format=%H','--','kprog/verify']).decode().strip(),files={n:hashlib.sha256(d).hexdigest() for n,(d,m) in files.items()})
ident['external_stage_sha256']={n:hashlib.sha256((R/n).read_bytes()).hexdigest() for n in ['prepare_ext.py','provenance.py','map_ext.py']}
ip=R/(phase+'-identity.json');ip.write_text(json.dumps(ident,indent=2)+'\n');add(ip)
with tarfile.open(R/(phase+'-input.tar.gz'),'w:gz') as t:
 for name,(data,mode) in files.items():
  m=tarfile.TarInfo(name);m.size=len(data);m.mode=mode;t.addfile(m,io.BytesIO(data))
(R/'jobs.json').write_text(json.dumps([dict(phase=phase,keys=keys,host=1)]))
(R/'schedule.done').write_text('complete\n')
print('packaged',len(keys),'requests',len(files),'members', (R/(phase+'-input.tar.gz')).stat().st_size,'bytes')
