from pathlib import Path
import json,subprocess,csv,collections,hashlib,tarfile,gzip
R=Path('/workspaces/kprog-raw/copyhelper');D=Path(__file__).resolve().parent;D.mkdir(parents=True,exist_ok=True)
before=json.loads((R/'before.json').read_text());ctrl=json.loads((R/'accepted-control-before.json').read_text());ctrl['arch']='arm64';ctrl['vlog']=ctrl['log'];allbefore=before+[ctrl]
after={}
for phase in ['pilot','batch1','batch2']:
 for x in json.loads((R/(phase+'-identity.json')).read_text())['records']:
  if x.get('mode')=='shared-verdict-index':x['log']=json.loads(x['index'])['log']
  if x.get('mode')=='same-retained-B':pass
  after[x['post']]=dict(x,arch='arm64')
x86=json.loads((R/'x86-identity.json').read_text())
for x in x86['records']:
 if x['mode']=='shared-verdict-index':x['log']=json.loads(x['index'])['log']
 after[x['post']]=dict(x,arch='x86')
assert all(r['post'] in after for r in allbefore)
assert all(after[r['post']].get('status') in ('accepted','refused') for r in allbefore)
assert after[ctrl['post']]['status']=='accepted','accepted control lost'
logs=list(dict.fromkeys(after[r['post']]['log'] for r in allbefore))
p=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vlog.py',*logs],stdin=subprocess.DEVNULL,capture_output=True,text=True,check=True);(R/'after-vlog.tsv').write_text(p.stdout)
vlogs={x.split('\t')[0]:x.split('\t') for x in p.stdout.splitlines()}
headers=['arch','app','post','control','before','after','B_index','checker_message','processed','stack','B','log','mode']
with (D/'programs.tsv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=headers,delimiter='\t');w.writeheader()
 for r in allbefore:
  x=after[r['post']];v=vlogs[x['log']]
  w.writerow(dict(arch=r['arch'],app=r['app'],post=r['post'],control=str(r['post']==ctrl['post']),before=r['status'],after=x['status'],B_index=v[2],checker_message=v[3],processed=v[4],stack=v[5],B=x['B'],log=x['log'],mode=x['mode']))
counts=[]
for arch,app in sorted({(r['arch'],r['app']) for r in before}):
 rs=[r for r in before if r['arch']==arch and r['app']==app]
 counts.append(dict(arch=arch,app=app,requests=len(rs),before_accepted=sum(r['status']=='accepted' for r in rs),after_accepted=sum(after[r['post']]['status']=='accepted' for r in rs),after_refused=sum(after[r['post']]['status']=='refused' for r in rs)))
with (D/'counts.tsv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=list(counts[0]),delimiter='\t');w.writeheader();w.writerows(counts)
(R/'counts.json').write_text(json.dumps(counts,indent=2)+'\n')
for x in json.loads((R/'native-input-identities.json').read_text()):
 assert hashlib.sha256(Path(x['native']).read_bytes()).hexdigest()==x['sha256']
rows=[]
for g in [R/'gen',R/'gen-x86']:
 for d in sorted(g.iterdir()):
  p=d/'gen.json'
  if not p.exists():continue
  r=json.loads(p.read_text());r['gen_json']=str(p);rows.append(r)
(D/'generation.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in rows));assert len(rows)==34
for n in ['before.json','before-vlog.tsv','after-vlog.tsv','accepted-control-before.json','accepted-control-comparison.txt','native-input-identities.json','pilot-comparisons.json','pilot-identity.json','batch1-identity.json','batch2-identity.json','x86-batch1-identity.json','x86-identity.json','production-commit.txt','scope-commit.txt','base-commit.txt','production-source.sha256','production-stat.txt','candidate.patch','fill-check.c','fill-check.log','copy-counterexamples.json','check-fill.py','check-x86.py','zero-x86-render.txt','nonzero-x86-render.txt','arm64-requests.tsv','x86-requests.tsv','after-source.json','before-source.json','pilot-guest-identity.txt','batch1-guest-identity.txt','batch2-guest-identity.txt']:
 (D/n).write_bytes((R/n).read_bytes())
with tarfile.open(D/'checker-evidence.tar.gz','w:gz') as t:
 for p in sorted((R/'evidence').iterdir()):t.add(p,arcname='windows/'+p.name,recursive=False)
 for vdir in ['verdicts','verdicts-x86']:
  for p in sorted((R/vdir).iterdir()):t.add(p,arcname=vdir+'/'+p.name,recursive=False)
 for p in sorted((R/'contexts').iterdir()):t.add(p,arcname='contexts/'+p.name,recursive=False)
# Shared index reuse names a retained log outside this task; include that evidence too.
for x in after.values():
 if x['mode']=='shared-verdict-index' and x['log'] not in [str(p) for vd in ['verdicts','verdicts-x86'] for p in (R/vd).glob('*.log.gz')]:
  (D/'retained-index-log.log.gz').write_bytes(Path(x['log']).read_bytes())
print(json.dumps(counts));print('control accepted; generated 34; all named verdicts recorded')
