from pathlib import Path
import hashlib,json,os,shutil,tempfile,time
R=Path('/workspaces/kprog-raw/verify-fix-armfix4-20261202')
rows=[l.split('\t') for l in (R/'application.tsv').read_text().splitlines()]
groups={}
for r in rows:
 h=hashlib.sha256()
 for b in (r[3].encode(),Path(r[4]).read_bytes(),Path(r[5]).read_bytes()):
  h.update(len(b).to_bytes(8,'little'));h.update(b)
 groups.setdefault(h.hexdigest(),[]).append(r)
while (R/'phase').read_text().strip()=='application-generation':
 for signature,group in groups.items():
  producer=None
  for r in group:
   src=R/'gen'/(r[0]+'-'+r[2]);p=src/'gen.json'
   if not p.exists():continue
   try:rec=json.loads(p.read_text())
   except json.JSONDecodeError:continue
   if rec['status']=='generated' and 'generated_from' not in rec:
    producer=(src,rec);break
  if producer is None:continue
  src,rec=producer
  for r in group:
   key=r[0]+'-'+r[2];dst=R/'gen'/key
   if dst.exists() or (Path('/var/tmp/kprog-tmp/armfix4')/key).exists():continue
   tmp=Path(tempfile.mkdtemp(prefix='.alias-',dir=R/'gen'))
   try:
    for name in ('trusted_arm64.bpf.o','trusted_arm64.proof.o','generation.log','cache.json'):
     p=src/name
     if p.exists():shutil.copyfile(p,tmp/name)
    art=json.loads((src/'artifacts.json').read_text())
    art.update(simulator_object=str(dst/'trusted_arm64.bpf.o'),native_proof_object=str(dst/'trusted_arm64.proof.o'))
    (tmp/'artifacts.json').write_text(json.dumps(art))
    alias=dict(rec,run=r[0],app=r[1],post=r[2],entry=r[3],generated_from=src.name,input_signature=signature)
    (tmp/'gen.json').write_text(json.dumps(alias))
    if dst.exists() or (Path('/var/tmp/kprog-tmp/armfix4')/key).exists():continue
    try:os.rename(tmp,dst)
    except OSError:
     if dst.exists():continue
     raise
    with (R/'aliases.jsonl').open('a') as f:f.write(json.dumps(dict(key=key,generated_from=src.name,input_signature=signature))+'\n')
    print('reused',src.name,'for',key,flush=True)
   finally:
    if tmp.exists():shutil.rmtree(tmp)
 time.sleep(3)
