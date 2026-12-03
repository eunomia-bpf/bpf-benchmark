from pathlib import Path
import json,collections,time,csv
D=Path('/workspaces/kprog-raw/vindex');inventory=json.loads((D/'inventory.json').read_text());out={};verdicts=[];gens=[];tables=[]
for p,size,mtime in inventory:
 n=Path(p).name
 if n.endswith('.json') and size<200000 and ('post-' in n or n in ('load.json','result.json','gen.json')):
  try:d=json.loads(Path(p).read_text())
  except (ValueError,OSError):continue
  if not isinstance(d,dict):continue
  if d.get('status') in ('accepted','refused') and ('key' in d or 'post' in d):verdicts.append(dict(path=p,mtime=mtime,data=d))
  elif n=='gen.json' and d.get('status')=='generated':gens.append(dict(path=p,mtime=mtime,data=d))
 if n.endswith('.json') and ('identity' in n or 'manifest' in n) and size<30000000:
  try:d=json.loads(Path(p).read_text())
  except (ValueError,OSError):continue
  if isinstance(d,dict):out[p]=d
 if n.endswith('.tsv') and size<5000000:
  try:
   with Path(p).open() as f:
    first=f.readline()
    if ('log\t' in first or '\tlog\n' in first or 'after_log' in first) and ('status' in first or 'verdict' in first or 'after' in first):
     f.seek(0);rows=list(csv.DictReader(f,delimiter='\t'));tables.append(dict(path=p,rows=rows))
  except (UnicodeError,OSError,csv.Error):continue
(D/'scout.json').write_text(json.dumps(dict(verdicts=verdicts,generations=gens,identities=out,tables=tables)))
print('verdicts',len(verdicts),'generations',len(gens),'identities',len(out),'tables',len(tables),flush=True)
print('verdict schemas',collections.Counter(tuple(sorted(v['data'])) for v in verdicts).most_common(8),flush=True)
print('identity schemas',collections.Counter(tuple(sorted(v)) for v in out.values()).most_common(12),flush=True)
