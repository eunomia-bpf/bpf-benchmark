from pathlib import Path
import tarfile,json,io,hashlib
R=Path('/workspaces/kprog-raw/arange161');old='arange161-003';new='arange161-004';files={}
with tarfile.open(R/(old+'-input.tar.gz')) as t:
 for m in t:
  n=m.name.replace(old,new);files[n]=(t.extractfile(m).read(),m.mode)
for x in ['trusted_arm64.bpf.o','trusted_arm64.proof.o']:
 p=Path('/workspaces/kprog-raw/arange160/final/gen/arm64_qemu_corpus_19700101_000003_665543-post-fSeJSO')/x;files[str(p.relative_to('/workspaces'))]=(p.read_bytes(),0o644)
ip='kprog-raw/arange161/'+new+'-identity.json';ident=json.loads(files[ip][0]);ident['phase']=new;ident['files']={n:hashlib.sha256(v[0]).hexdigest() for n,v in files.items() if n!=ip};data=json.dumps(ident,indent=2).encode()+b'\n';files[ip]=(data,0o644);(R/(new+'-identity.json')).write_bytes(data)
with tarfile.open(R/(new+'-input.tar.gz'),'w:gz') as t:
 for n,(data,mode) in files.items():
  m=tarfile.TarInfo(n);m.size=len(data);m.mode=mode;t.addfile(m,io.BytesIO(data))
(R/'jobs.json').write_text(json.dumps([dict(phase=new,keys=ident['keys'],host=1)])+'\n')
s=(R/'load.py').read_text().replace('arange161-load','arange161-retry-load');(R/'load-retry.py').write_text(s)
