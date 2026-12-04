from pathlib import Path
import json,csv
R=Path('/workspaces/kprog-raw/xcensus16');M=Path('/workspaces/repository');base={b['post'] for b in json.loads(Path('/workspaces/kprog-raw/xcensus14/baseline.json').read_text())};out={}
def add(obj,log,utility,evidence,receipt):
 obj=Path(obj);log=Path(log);gp=obj.parent/'gen.json';vp=log.with_suffix('').with_suffix('.json')
 if not gp.is_file() or not vp.is_file():return
 g=json.loads(gp.read_text());v=json.loads(vp.read_text())
 if g['post'] not in base or not g['run'].startswith('x86_') or v['status'] not in ('accepted','refused'):return
 out[str(obj),str(vp)]=dict(post=g['post'],key=obj.parent.name,object=str(obj),gen_json=str(gp),loader_json=str(vp),verifier_log=str(log),status=v['status'],verify_commit=utility,receipt=receipt,mtime=max(vp.stat().st_mtime,gp.stat().st_mtime),source_commit=g['source_commit'],utility_evidence=evidence)
D=M/'kprog/results/verify-tasks/copyhelper'
for p in D.glob('*identity.json'):
 d=json.loads(p.read_text())
 if not isinstance(d,dict) or not d.get('verify_commit'):continue
 for e in d.get('records',[]):
  if e.get('B') and e.get('log'):add(e['B'],e['log'],d['verify_commit'],str(p.relative_to(M)),str(D.relative_to(M)))
D=M/'kprog/results/verify-tasks/pside';readme=' '.join((D/'README.md').read_text().split());utility='508fd438b146880fc4b7de0b44b8087745cb7257';assert 'verification tool source is commit `'+utility+'`' in readme
raw=Path('/workspaces/kprog-raw/pside')
for e in json.loads((raw/'masked5-comparison.json').read_text()):
 obj=Path(e['object']);log=raw/'masked5-verdicts'/(obj.parent.name+'.log.gz');add(obj,log,utility,str((D/'README.md').relative_to(M)),str(D.relative_to(M)))
(R/'recent-origins.json').write_text(json.dumps(list(out.values()),indent=2));print('recent task records',len(out),'accepted',sum(x['status']=='accepted' for x in out.values()))
p=R/'refresh-index.py';s=p.read_text();needle="a=json.loads((P/'retained-index.json').read_text())";s=s.replace(needle,needle+"\na+=json.loads((R/'recent-origins.json').read_text())");p.write_text(s)
p=R/'report.py';s=p.read_text().replace("'migration.json','provenance-check.json'", "'migration.json','recent-origins.json','provenance-check.json'");p.write_text(s)
