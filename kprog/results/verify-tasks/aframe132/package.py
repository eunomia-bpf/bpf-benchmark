from pathlib import Path
import tarfile,io,json,sys
r=Path('/workspaces/kprog-raw/aframe132');gen,batch=sys.argv[1:]
with tarfile.open('/workspaces/kprog-raw/aframe76/batch-003.tar.gz') as old,tarfile.open(r/f'batch-{batch}.tar.gz','w:gz') as new:
 for m in old.getmembers():
  name=m.name.replace('batch-003','batch-'+batch);data=old.extractfile(m).read()
  if '/gen-batch-'+batch+'/' in name:
   rel=name.split('/gen-batch-'+batch+'/')[1];data=(r/('gen-'+gen)/rel).read_bytes()
   if name.endswith('artifacts.json'):
    j=json.loads(data);base='/workspaces/kprog-raw/aframe76/load/gen-batch-'+batch+'/'+rel.split('/')[0]
    j['simulator_object']=base+'/trusted_arm64.bpf.o';j['native_proof_object']=base+'/trusted_arm64.proof.o'
    j['native_object']='/workspaces/'+next(x.name for x in old.getmembers() if x.name.endswith('/request.native.o'));data=json.dumps(j).encode()
  if name.endswith('/verify-guest.py'): data=Path('/var/tmp/kprog-worktrees/kprog-aframe132/kprog/verify/verify_guest.py').read_bytes()
  n=tarfile.TarInfo(name);n.size=len(data);n.mode=m.mode;new.addfile(n,io.BytesIO(data))
print('packed',batch)
