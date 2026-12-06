from pathlib import Path
import json,tarfile,io,hashlib,subprocess
R=Path('/workspaces/kprog-raw/aframe177');P=Path('/workspaces/kprog-raw/aframe174');phase='aframe177-000'
sha=lambda b:hashlib.sha256(b).hexdigest()
old=json.loads((P/'records.json').read_text());key,x=next(iter(old.items()));files={}
with tarfile.open(P/'aframe174-000-input.tar.gz') as t:
 for m in t:
  if m.name.endswith('-identity.json'):continue
  name=m.name.replace('kprog-raw/aframe174/gen/','kprog-raw/aframe174/gen2/').replace('kprog-raw/aframe174/aframe174-000.tsv','kprog-raw/aframe177/aframe177-000.tsv')
  files[name]=(t.extractfile(m).read(),m.mode)
art=json.loads(files['kprog-raw/aframe174/gen2/'+key+'/artifacts.json'][0])
for field in ('simulator_object','native_proof_object'):
 assert art[field].removeprefix('/workspaces/') in files
assert files[art['simulator_object'].removeprefix('/workspaces/')][0]==Path(x['B']).read_bytes()
ident=dict(phase=phase,keys=[key],source_commit=x['source_commit'],verify_commit=x['verify_commit'],files={n:sha(b) for n,(b,m) in files.items()})
ip=R/(phase+'-identity.json');ip.write_text(json.dumps(ident,indent=2)+'\n');files['kprog-raw/aframe177/'+ip.name]=(ip.read_bytes(),0o644)
with tarfile.open(R/(phase+'-input.tar.gz'),'w:gz') as t:
 for n,(b,mode) in files.items():
  m=tarfile.TarInfo(n);m.size=len(b);m.mode=mode;t.addfile(m,io.BytesIO(b))
load=(P/'load.py').read_text().replace('aframe174','aframe177').replace('20174','20177')
load=load.replace("str(HOST),'--device'","str(HOST),'--device'")
load=load.replace("+PREFIX+'/gen '","+'kprog-raw/aframe174/gen2 '")
assert "kprog-raw/aframe174/gen2 " in load
(R/'load.py').write_text(load)
server=(P/'server.py').read_text().replace('aframe174','aframe177').replace('20174','20177');(R/'server.py').write_text(server)
(R/'jobs.json').write_text(json.dumps([dict(phase=phase,keys=[key],host=177)],indent=2)+'\n');(R/'schedule.done').write_text('complete\n')
x.update(prior_status=x['status'],status='existing-claim-first-load-pending',claim_owner='aframe174',prior_load_error_log=str(P/'results/aframe174-000'/(key+'.log.gz')),batch=phase)
(R/'records.json').write_text(json.dumps({key:x},indent=2)+'\n')
(R/'transfer-check.json').write_text(json.dumps(dict(members=len(files),artifact_paths_present=True,B_byte_identical=True,source_commit=x['source_commit'],verify_commit=x['verify_commit'],archive_sha256=sha((R/(phase+'-input.tar.gz')).read_bytes())),indent=2)+'\n')
print('transfer checked:',len(files),'members; original gen2 paths; B bytes identical')
