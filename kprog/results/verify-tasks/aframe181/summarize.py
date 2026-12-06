from pathlib import Path
import json,datetime,re
raw=Path('/workspaces/kprog-raw/aframe181');out={'snapshot_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source_commit':'726f8c89f6456d8e8d5432684ae8e5ece7943d2d','request':'post-5VMIVk','address_space_limit_kib':6291456,'phases':{}}
rcs={}
p=raw/'phases.tsv'
if p.exists():
 for l in p.read_text().splitlines():
  n,r=l.split('\t');rcs[n]=int(r)
for n in ['generation','preprocess','diagnostic-frontend','state-simplify','promotion']:
 d={'returncode':rcs.get(n)};p=raw/(n+'.time')
 if p.exists():
  for l in p.read_text().splitlines():
   if 'Maximum resident set size' in l:d['maximum_resident_kib']=int(l.rsplit(':',1)[1])
   if 'Elapsed (wall clock)' in l:d['elapsed']=l.split('): ',1)[-1].strip()
   if 'Command terminated by signal' in l:d['termination_signal']=int(l.split()[-1])
 p=raw/(n+'.log');last=None
 if p.exists():
  with p.open(errors='replace') as f:
   for l in f:
    if l.startswith('Running pass:'):last=l.strip()
 if last:d['last_pass']=last
 if n=='generation':
  p=raw/'generation.rc';d['returncode']=int(p.read_text()) if p.exists() else None
 out['phases'][n]=d
p=raw/'candidate-instructions.json'
if p.exists():out['candidate_instructions']=json.loads(p.read_text())
(raw/'measurement-summary.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
