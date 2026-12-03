from pathlib import Path
import hashlib,json,shutil,time
R=Path('/workspaces/kprog-raw/acensus18');O=R.parent/'acensus2'
keys=[r.split('\t')[0]+'-'+r.split('\t')[2] for r in (R/'retry-requests.tsv').read_text().splitlines()]
done={json.loads(line)['key'] for line in (R/'published.jsonl').read_text().splitlines()} if (R/'published.jsonl').exists() else set()
while len(done)<len(keys):
 for k in keys:
  if k in done:continue
  src=R/'gen'/k;p=src/'gen.json'
  if not p.exists() or time.time()-p.stat().st_mtime<3:continue
  g=json.loads(p.read_text())
  if 'source_commit_end' not in g:continue
  dst=O/'gen'/k;save=R/'previous-generation'/k
  if not save.exists():
   save.parent.mkdir(exist_ok=True);shutil.copytree(dst,save)
  if g['status']=='generated':
   new=dst.with_name(dst.name+'-acensus18-ready')
   if not new.exists():shutil.copytree(src,new)
   old=json.loads((dst/'gen.json').read_text())
   assert old['status']=='error',k
   for f in sorted(new.iterdir(),key=lambda f:f.name=='gen.json'):
    if f.is_file():shutil.copyfile(f,dst/f.name)
   art=json.loads((dst/'artifacts.json').read_text())
   art['native_proof_object']=str(dst/'trusted_arm64.proof.o');art['simulator_object']=str(dst/'trusted_arm64.bpf.o')
   (dst/'artifacts.json').write_text(json.dumps(art))
   shutil.rmtree(new)
  rec=dict(key=k,status=g['status'],source_commit=g['source_commit'],source_commit_end=g['source_commit_end'],generation_dir=str(src),previous_generation=str(save))
  if g['status']=='generated':rec['B_sha256']=hashlib.sha256((src/'trusted_arm64.bpf.o').read_bytes()).hexdigest()
  with (R/'published.jsonl').open('a') as f:f.write(json.dumps(rec)+'\n')
  print(k,g['status'],'published' if g['status']=='generated' else 'recorded',flush=True);done.add(k)
 time.sleep(3)
(R/'publish.done').write_text(str(len(done))+'\n')
