from pathlib import Path
from collections import Counter
import csv,json,subprocess,datetime
R=Path('/workspaces/kprog-raw/xcensus13');O=R/'receipt';ds=[json.loads(l) for l in (R/'decisions.jsonl').read_text().splitlines()];rows=list(csv.DictReader((O/'verdicts.tsv').open(),delimiter='\t'));counts=list(csv.DictReader((O/'counts.tsv').open(),delimiter='\t'));assert len(rows)==len({r['post'] for r in rows})==391
by={r['post']:r for r in rows};equivalence=[]
for d in ds:
 if d['mode']!='retained':continue
 c=d['retained'];new=str(Path(d['current_gen_json']).parent/'trusted_x86.bpf.o');p=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py',c['object'],new],stdin=subprocess.DEVNULL,capture_output=True,text=True,check=True);assert p.stdout.startswith('same '),(d['post'],p.stdout)
 assert by[d['post']]['status']==c['status'];assert by[d['post']]['refresh_state'] in ('same-B-retained','changed-B-first-load');equivalence.append(dict(post=d['post'],retained=c['object'],generated=new,comparison=p.stdout.strip()))
for r in rows:
 assert r['source_commit'] or r['status']=='without-P',r['post']
 if r['status'] in ('accepted','refused','load-error'):
  assert r['loaded_source_commit'] and r['verify_commit'],r['post'];v=json.loads(Path(r['loader_json']).read_text());assert v['status']==r['status'] and v['key']==r['run']+'-'+r['post'],r['post']
 if r['refresh_state'] in ('pending-generation','pending-first-load'):assert r['status']==r['before_1140Z']
for c in counts[:-1]:
 xs=[r for r in rows if r['app']==c['application']];assert len(xs)==int(c['requests']);assert sum(r['status']=='accepted' for r in xs)==int(c['accepted']);assert sum(r['status'] in ('accepted','refused') for r in xs)==int(c['loaded'])
assert sum(r['before_1140Z']=='accepted' and r['status']=='refused' for r in rows)==0
ledger=list(csv.DictReader((O/'task-accepted-ledger.tsv').open(),delimiter='\t'));assert all(r['source_commit'] and r['verify_commit'] for r in ledger)
with (O/'equivalence.tsv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=['post','retained','generated','comparison'],delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(equivalence)
result=dict(time=datetime.datetime.now(datetime.timezone.utc).isoformat(),requests=len(rows),checked_retained_equivalences=len(equivalence),accepted_to_refused=0,task_accepted_with_provenance=len(ledger),new_loads=0,refresh_complete=False)
(O/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
