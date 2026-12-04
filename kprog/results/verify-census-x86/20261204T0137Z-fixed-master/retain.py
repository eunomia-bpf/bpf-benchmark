from pathlib import Path
import json,csv,runpy,sys,subprocess,os
R=Path('/workspaces/kprog-raw/xcensus18');T=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools')
sys.argv=['bsame','--digest'];canon=runpy.run_path(str(T/'bsame.py'))['canon']
cache=json.loads(Path('/workspaces/kprog-raw/xcensus16/digest-cache.json').read_text());cache.update(json.loads((R/'digest-cache.json').read_text()) if (R/'digest-cache.json').exists() else {})
known=json.loads(Path('/workspaces/kprog-raw/xcensus16/retained-index.json').read_text());by={};logorigins={}
for c in known:
 by.setdefault(c['post'],[]).append(c)
 if c.get('verify_commit'):logorigins.setdefault(c['verifier_log'],c)
for c in csv.DictReader(open('/workspaces/kprog-raw/coordinator/vindex.tsv'),delimiter='\t'):cache.setdefault(c['object'],c['B_digest'])
for xs in by.values():xs.sort(key=lambda c:c['mtime'],reverse=True)
def digest(p):
 if p not in cache:cache[p]=canon(p)[0]
 return cache[p]
def retain(d):
 if d.get('mode')=='retained-index':
  origin=logorigins.get(d['verifier_log'])
  if origin:d.update(verify_commit=origin['verify_commit'],retained_receipt=origin)
  return d
 if d['status']!='pending-load':return d
 dg=digest(d['object']);matches=[]
 for c in by.get(d['post'],[]):
  p=c['object']
  if not c.get('verify_commit') or not (Path(p).exists() or Path(p+'.zst').exists()):continue
  if digest(p)==dg:matches.append(c)
 if not matches:return d
 if len({c['status'] for c in matches})!=1:
  d.update(status='retained-context-conflict',retained_conflicts=matches,error='same B has conflicting retained observations; reconcile load contexts');return d
 c=matches[0];p=subprocess.run(['python3',str(T/'bsame.py'),c['object'],d['object']],stdin=subprocess.DEVNULL,capture_output=True,text=True,check=True);assert p.stdout.startswith('same ')
 d.update(status=c['status'],mode='retained-bsame',retained_receipt=c,retained_comparison=p.stdout.strip(),verifier_log=c['verifier_log'],loaded_object=c['object'],verify_commit=c['verify_commit'])
 return d
if __name__=='__main__':
 for p in (R/'decisions').glob('*.json'):
  d=retain(json.loads(p.read_text()));tmp=p.with_suffix('.tmp');tmp.write_text(json.dumps(d,indent=2));os.replace(tmp,p)
 (R/'digest-cache.json').write_text(json.dumps(cache));print('retained comparisons updated',flush=True)
