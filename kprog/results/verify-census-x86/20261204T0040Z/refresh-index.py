from pathlib import Path
import subprocess,json
P=Path('/workspaces/kprog-raw/xcensus14');R=Path('/workspaces/kprog-raw/xcensus16')
subprocess.run(['python3',str(P/'refresh-index.py')],stdin=subprocess.DEVNULL,check=True)
a=json.loads((P/'retained-index.json').read_text())
a+=json.loads((R/'recent-origins.json').read_text())
# Read each completed first load from its recorded generation directory.
for p in R.glob('load-tools-*.json'):
 d=json.loads(p.read_text());vd=Path(d['verdict_dir'])
 for v in vd.glob('*.json'):
  obj=Path(d['generation_dir'])/v.stem/'trusted_x86.bpf.o';g=json.loads((obj.parent/'gen.json').read_text());vr=json.loads(v.read_text())
  if vr['status'] not in ('accepted','refused'):continue
  a.append(dict(post=g['post'],key=v.stem,object=str(obj),gen_json=str(obj.parent/'gen.json'),loader_json=str(v),verifier_log=str(v.with_suffix('.log.gz')),status=vr['status'],verify_commit=d['verify_commit'],receipt=str(R),mtime=max(v.stat().st_mtime,(obj.parent/'gen.json').stat().st_mtime),source_commit=g['source_commit']))
(R/'retained-index.json').write_text(json.dumps(a,indent=2))
for fn in ('enrich.py','refresh.py'):subprocess.run(['python3',str(R/fn)],stdin=subprocess.DEVNULL,check=True)
