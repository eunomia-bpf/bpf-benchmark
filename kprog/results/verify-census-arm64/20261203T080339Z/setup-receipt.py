from pathlib import Path
import json,shutil,tarfile
R=Path('/workspaces/kprog-raw/acensus16');P=R.parent/'acensus15';ROOT=Path('/workspaces/repository');PREV=ROOT/'kprog/results/verify-census-arm64/20261203T074606Z'
start=json.loads((PREV/'identities.json').read_text())['retained'];(R/'start-load-index.json').write_text(json.dumps(start,indent=2)+'\n')
shutil.copyfile(P/'requests.tsv',R/'requests.tsv')
fresh=json.loads((P/'fresh-identity.json').read_text());fresh['per_program']={k:v for k,v in fresh['per_program'].items() if v.get('phase','').startswith('acensus16')}
key='arm64_qemu_corpus_19700101_000002_713901-post-HXZjsk';D=R/'afuncm2';proof=ROOT/'kprog/results/verify-tasks/afuncm2';prov=json.loads((proof/'provenance.json').read_text())
with tarfile.open(proof/'evidence.tar.gz') as t:
 for name in ('gen.json',):
  (D/name).write_bytes(t.extractfile('gen/'+key+'/'+name).read())
shutil.copyfile(D/(key+'.json'),D/'load.json');shutil.copyfile(D/(key+'.log.gz'),D/'load.log.gz')
gen=json.loads((D/'gen.json').read_text());files=prov['files']
rec=dict(key=key,phase='afuncm2',generation=gen,records_dir=str(D),verify_commit=prov['verify_commits']['kprog/verify/gen.py'],B_sha256=files['/workspaces/kprog-raw/afuncm2/gen/'+key+'/trusted_arm64.bpf.o'],proof_sha256=files['/workspaces/kprog-raw/afuncm2/gen/'+key+'/trusted_arm64.proof.o'],external_receipt='kprog/results/verify-tasks/afuncm2',landed_commit='e844148e79a5ccb57668a883832d0a13f0f5bc3e',verdict=json.loads((D/'load.json').read_text()))
(R/'afuncm-import.json').write_text(json.dumps(rec,indent=2)+'\n')
(R/'verdicts').mkdir(exist_ok=True)
shutil.copyfile(D/'load.json',R/'verdicts'/(key+'.json'))
fresh['per_program'][key]=rec
for k,v in fresh['per_program'].items():
 for suffix in ('.json','.log.gz'):
  src=P/'verdicts'/(k+suffix)
  if src.exists():shutil.copyfile(src,R/'verdicts'/src.name)
(R/'fresh-identity.json').write_text(json.dumps(fresh,indent=2)+'\n')
s=(P/'receipt.py').read_text().replace("R=Path('/workspaces/kprog-raw/acensus15')","R=Path('/workspaces/kprog-raw/acensus16')").replace('20261203T070959Z','20261203T074606Z').replace("startswith('acensus15-')","startswith('acensus16-')").replace("glob('acensus15-*-*.tar.gz')","glob('acensus16-*-*.tar.gz')")
s=s.replace("elif k in prev and prev[k]['phase']==phase", "elif k in prev and prev[k]['phase']==phase")
s=s.replace("'generate.rc','receipt.py','fresh-identity.json'", "'generate.rc','receipt.py','fresh-identity.json','afuncm-import.json','extra-requests.tsv','generate-extra.sh','generate-extra.log','generate-extra.pid','transfer-audit.json'")
s=s.replace("if vp.exists():index[k]=dict(rec,verdict=json.loads(vp.read_text()))","if vp.exists():index[k]=dict(rec,verdict=json.loads(vp.read_text()))")
(R/'receipt.py').write_text(s)
for phase in ['acensus16-01-a','acensus16-01-b','acensus16-02-a','acensus16-03-a','acensus16-03-b']:
 for suffix in ['-input.tar.gz','-result.tar.gz']:
  p=P/(phase+suffix)
  if p.is_file():shutil.copyfile(p,R/p.name)
print('FRESH_IMPORTED',[(k.split('-post-')[-1],v['phase']) for k,v in fresh['per_program'].items()])
