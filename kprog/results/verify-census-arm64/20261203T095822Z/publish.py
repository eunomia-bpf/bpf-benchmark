from pathlib import Path
import json,shutil,time,hashlib
R=Path('/workspaces/kprog-raw/acensus19');O=R.parent/'acensus2'
keys=[a[0]+'-'+a[2] for l in (R/'requests.tsv').read_text().splitlines() if (a:=l.split('\t'))]
done=set()
while len(done)<len(keys):
 for k in keys:
  if k in done:continue
  src=R/'gen'/k;p=src/'gen.json'
  if not p.exists() or time.time()-p.stat().st_mtime<3:continue
  g=json.loads(p.read_text())
  if 'source_commit_end' not in g:continue
  dst=O/'gen'/k;save=R/'previous-generation'/k;save.parent.mkdir(exist_ok=True)
  if dst.exists() and not save.exists():shutil.copytree(dst,save)
  if g['status']=='generated':
   stage=O/'gen'/(k+'-acensus19-ready')
   if stage.exists():shutil.rmtree(stage)
   shutil.copytree(src,stage)
   a=json.loads((stage/'artifacts.json').read_text());a.update(native_proof_object=str(dst/'trusted_arm64.proof.o'),simulator_object=str(dst/'trusted_arm64.bpf.o'));(stage/'artifacts.json').write_text(json.dumps(a))
   if dst.exists():shutil.rmtree(dst)
   stage.rename(dst)
  rec=dict(key=k,status=g['status'],generation_dir=str(src),source_commit=g['source_commit'],source_commit_end=g['source_commit_end'])
  with (R/'published.jsonl').open('a') as f:f.write(json.dumps(rec)+'\n')
  done.add(k);print(k,g['status'],flush=True)
 time.sleep(3)
(R/'publish.done').write_text(str(len(done))+'\n')
