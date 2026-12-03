from pathlib import Path
import sys,runpy,json,datetime,hashlib,subprocess
R=Path('/workspaces/kprog-raw/xcensus13');G=Path('/workspaces/kprog-raw/xcensus12');sys.argv=['bsame','--digest'];canon=runpy.run_path('/workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py')['canon']
index=json.loads((R/'retained-index.json').read_text());by={};cache=json.loads((R/'digest-cache.json').read_text()) if (R/'digest-cache.json').exists() else {}
for x in index:by.setdefault(x['post'],[]).append(x)
def digest(p):
 if p not in cache:cache[p]=canon(p)[0]
 return cache[p]
base={x['post']:x for x in json.loads((R/'baseline.json').read_text())};rows=[]
for gj in sorted((G/'gen').glob('*/gen.json')):
 g=json.loads(gj.read_text());post=g['post'];obj=str(gj.parent/'trusted_x86.bpf.o');d=dict(post=post,key=gj.parent.name,current_gen_json=str(gj),source_commit=g['source_commit'],source_diff=g.get('source_diff',''))
 if g['status']!='generated':rows.append(dict(d,mode='generation-error',status='generation-error',error=g.get('error','')));continue
 dg=digest(obj);candidates=list(reversed(by.get(post,[])));latest=candidates[0] if candidates else None;match=None
 if latest:d['latest_retained']=latest;d['latest_comparison']='same' if dg==digest(latest['object']) else 'different'
 # An already retained accepted verdict for exactly this B takes precedence over a loader process error.
 matches=[]
 for c in candidates:
  if dg==digest(c['object']):matches.append(c)
 if matches:match=next((c for c in matches if c['status']=='accepted' and c['source_commit'] and c['verify_commit']),next((c for c in matches if c['status']=='accepted'),matches[0]))
 old=str(Path(base[post]['gen_json']).parent/'trusted_x86.bpf.o');d.update(B_sha256=hashlib.sha256(Path(obj).read_bytes()).hexdigest(),canonical_sha256=dg,baseline_comparison='same' if dg==digest(old) else 'different',compared_retained=len(candidates),matching_retained=len(matches))
 if match:d.update(mode='retained',status=match['status'],retained=match)
 else:d.update(mode='needs-load',status='pending-load')
 rows.append(d)
(R/'digest-cache.json').write_text(json.dumps(cache));(R/'decisions.jsonl').write_text(''.join(json.dumps(d,sort_keys=True)+'\n' for d in rows))
reqs={l.split('\t')[2]:l for l in (G/'requests.tsv').read_text().splitlines()};(R/'pending-loads.tsv').write_text(''.join(reqs[d['post']]+'\n' for d in rows if d['mode']=='needs-load'))
(R/'comparison-counts.json').write_text(json.dumps({m:sum(x['mode']==m for x in rows) for m in sorted({x['mode'] for x in rows})}))
print(datetime.datetime.now(datetime.timezone.utc).isoformat(),'generated',len(rows),'of 202', (R/'comparison-counts.json').read_text(),flush=True)
for d in rows:print(d['post'],d['status'],d['mode'],d.get('latest_comparison',''),d.get('retained',{}).get('receipt',''),flush=True)
