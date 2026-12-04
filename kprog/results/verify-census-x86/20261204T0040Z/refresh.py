from pathlib import Path
from collections import Counter
import sys,json,runpy,hashlib,subprocess,datetime
R=Path('/workspaces/kprog-raw/xcensus16');OLD=Path('/workspaces/kprog-raw/xcensus12');M=Path('/workspaces/repository')
sys.argv=['bsame','--digest'];canon=runpy.run_path('/workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py')['canon']
cache=json.loads((R/'digest-cache.json').read_text()) if (R/'digest-cache.json').exists() else {}
def digest(p):
 p=str(p)
 if p not in cache:cache[p]=canon(p)[0]
 return cache[p]
def fullhash(p):
 p=Path(p);return hashlib.sha256(p.read_bytes() if p.exists() else subprocess.check_output(['zstd','-dcq',str(p)+'.zst'])).hexdigest()
idx=json.loads((R/'retained-index.json').read_text());by={}
for c in idx:by.setdefault(c['post'],[]).append(c)
for xs in by.values():xs.sort(key=lambda c:c['mtime'],reverse=True)
gens={}
for folder in (OLD/'gen',Path('/workspaces/kprog-raw/xcensus14/gen'),R/'gen'):
 for gj in sorted(folder.glob('*/gen.json')):
  g=json.loads(gj.read_text());gens[g['post']]=(gj,g)
base={b['post']:b for b in json.loads((R/'baseline.json').read_text())};rows=[]
for post,(gj,g) in sorted(gens.items()):
 obj=gj.parent/'trusted_x86.bpf.o';d=dict(post=post,key=gj.parent.name,current_gen_json=str(gj),source_commit=g['source_commit'],source_diff=g.get('source_diff',''))
 if g['status']!='generated':rows.append(dict(d,mode='generation-error',status='generation-error',error=g.get('error','')));continue
 dg=digest(obj);cs=by.get(post,[]);matches=[c for c in cs if digest(c['object'])==dg]
 d.update(B_sha256=fullhash(obj),canonical_sha256=dg,compared_retained=len(cs),matching_retained=len(matches))
 if cs:d.update(latest_retained=cs[0],latest_comparison='same' if digest(cs[0]['object'])==dg else 'different')
 if matches:
  c=next((c for c in matches if c['status']=='accepted' and c['source_commit'] and c['verify_commit']),next((c for c in matches if c['source_commit'] and c['verify_commit']),matches[0]));d.update(mode='retained',status=c['status'],retained=c)
 else:d.update(mode='needs-load',status='pending-load')
 rows.append(d)
(R/'digest-cache.json').write_text(json.dumps(cache));(R/'refresh-decisions.jsonl').write_text(''.join(json.dumps(d,sort_keys=True)+'\n' for d in rows))
(R/'refresh-counts.json').write_text(json.dumps(dict(Counter(d['mode'] for d in rows)),indent=2)+'\n')
print(datetime.datetime.now(datetime.timezone.utc).isoformat(),(R/'refresh-counts.json').read_text().strip(),flush=True)
