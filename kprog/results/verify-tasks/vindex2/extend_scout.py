from pathlib import Path
import collections,csv,json,re
D=Path('/workspaces/kprog-raw/vindex2');O=Path('/workspaces/kprog-raw/vindex');S=json.loads((O/'scout.json').read_text());U=json.loads((D/'all-unmatched.json').read_text());ds=set()
for r in U:
 p=Path(r['log']).parent
 for d in (p,p.parent,p.parent.parent):
  if str(d).startswith('/workspaces/kprog-raw/'):ds.add(d)
added=collections.Counter()
for d in sorted(ds):
 try:files=[p for p in d.iterdir() if p.is_file() and p.stat().st_size<32000000]
 except OSError:continue
 for p in files:
  if p.suffix in ('.sha256','.txt'):
   if p.stat().st_size>2000000:continue
   try:text=p.read_text()
   except (OSError,UnicodeError):continue
   hashes={}
   for line in text.splitlines():
    m=re.fullmatch(r'([a-f0-9]{64})\s+\*?(/workspaces/\S+)',line)
    if m:hashes[m[2]]=m[1]
   if hashes:
    S['identities'][str(p)]={'files':hashes};added['hash_files']+=1
  elif p.suffix=='.jsonl':
   try:records=[json.loads(l) for l in p.read_text().splitlines() if l.strip()]
   except (OSError,ValueError):continue
   rows=[]
   for original in records:
    if not isinstance(original,dict):continue
    r=dict(original)
    log=r.get('verifier_log') or r.get('loader_log') or r.get('log') or ''
    if not isinstance(log,str) or not log.startswith('/'):continue
    r['log']=log
    r['gen_json']=r.get('retained_gen_json') or r.get('gen_json') or r.get('generation_record') or r.get('current_gen_json') or ''
    if isinstance(r.get('generation'),dict):
     g=r['generation'];r.setdefault('key',g.get('run','')+'-'+g.get('post',''))
    r.setdefault('status',r.get('verdict',r.get('after','')))
    rows.append(r)
   if rows:S['tables'].append(dict(path=str(p),rows=rows));added['jsonl_rows']+=len(rows)
(D/'scout-expanded.json').write_text(json.dumps(S));print(dict(added),flush=True)
# Produce a second pass using the historical request parser and exact hash checks.
s=(D/'backfill.py').read_text().replace("(OLD / 'scout.json')","(D / 'scout-expanded.json')")
s=s.replace("'matched.json'","'expanded-matched.json'").replace("'unmatched.json'","'expanded-unmatched.json'").replace("'summary.json'","'expanded-summary.json'")
s=s.replace("    values = {r['binary'] for r in candidates if r.get('binary')}","""    values = {r['binary'] for r in candidates if r.get('binary')}
    # Only a unique recorded binary hash in the load's own directory is usable.
    for directory in (lp.parent, lp.parent.parent):
        for _, manifest in bydir.get(str(directory), ()):
            values.update(value for path, value in hashes(manifest).items() if path.endswith('/verify-b'))
""")
(D/'expanded_backfill.py').write_text(s)
