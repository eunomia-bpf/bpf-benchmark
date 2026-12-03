from pathlib import Path
import json,tarfile,io,hashlib
ROOT=Path('/workspaces/repository');R=Path('/workspaces/kprog-raw/acensus16');P=ROOT/'kprog/results/verify-tasks/afuncm2';D=R/'afuncm2';D.mkdir(exist_ok=True);key='arm64_qemu_corpus_19700101_000002_713901-post-HXZjsk'
with tarfile.open(P/'evidence.tar.gz') as t:
 g=json.load(t.extractfile('gen/'+key+'/gen.json'))
 b=t.extractfile('afuncm2-result.tar.gz').read();(D/'afuncm2-result.tar.gz').write_bytes(b)
 with tarfile.open(fileobj=io.BytesIO(b)) as inner:
  print('nested names',[m.name for m in inner])
  for m in inner.getmembers():
   if key in m.name:
    data=inner.extractfile(m).read();p=D/Path(m.name).name;p.write_bytes(data);print('EXTRACT',p)
prov=json.loads((P/'provenance.json').read_text())
for name,h in prov['files'].items():
 if 'HXZjsk' in name:print('HASH',name,h)
(R/'afuncm-import-generation.json').write_text(json.dumps(g,indent=2)+'\n')
