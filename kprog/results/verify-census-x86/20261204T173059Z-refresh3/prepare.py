from pathlib import Path
from collections import Counter
import json,subprocess,sys,csv,datetime,os
sys.path.insert(0,'/workspaces/.agent-state/kprog-lanes/coordinator/tools')
from vindex import request_context
subprocess.run(['python3','/workspaces/kprog-raw/xcensus22/materialize.py'],stdin=subprocess.DEVNULL,check=True)
R=Path('/workspaces/kprog-raw/xcensus22');T=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools')
rows=[l.split('\t') for l in (R/'requests.tsv').read_text().splitlines()]
identity=json.loads((R/'verification-identity.json').read_text());globals_=json.loads((R/'resolved-globals.json').read_text())
old=json.loads(Path('/workspaces/kprog-raw/xcensus16/retained-index.json').read_text())
by={}
for r in old:by.setdefault(r['post'],[]).append(r)
for xs in by.values():xs.sort(key=lambda r:r['mtime'],reverse=True)
# The live index includes task verdicts added after the previous census index.
live=list(csv.DictReader(open('/workspaces/kprog-raw/coordinator/vindex.tsv'),delimiter='\t'))
for r in live:
 post='post-'+r['request'].split('-post-')[-1]
 if not r['request'].startswith('x86'):continue
 by.setdefault(post,[]).append(dict(object=r['object'],verifier_log=r['log'],status=r['verdict'],mtime=Path(r['log']).stat().st_mtime if Path(r['log']).exists() else 0,vindex_record=r))
for xs in by.values():xs.sort(key=lambda r:r['mtime'],reverse=True)
D=R/'decisions';D.mkdir(exist_ok=True);C=R/'contexts';C.mkdir(exist_ok=True)
for row in rows:
 key=row[0]+'-'+row[2];dest=D/(key+'.json');g=R/'gen'/key;gp=g/'gen.json'
 if dest.exists() or not gp.exists():continue
 try:gen=json.loads(gp.read_text())
 except json.JSONDecodeError:continue
 if gen['status']=='alias-wait':continue
 d=dict(post=row[2],app=row[1],key=key,gen_json=str(gp),source_commit=gen['source_commit'],source_diff=gen['source_diff'])
 assert gen['source_commit']==(R/'source-commit.txt').read_text().strip() and not gen['source_diff']
 if gen['status']!='generated':d.update(status='generation-error',error=gen.get('error'),error_head=gen.get('error_head'))
 else:
  obj=g/'trusted_x86.bpf.o';art=json.loads((g/'artifacts.json').read_text());sp=R/'inner'/(key+'.json');shapes=json.loads(sp.read_text()) if sp.exists() else {}
  resolved={}
  md=json.loads(Path(row[5]).read_text())
  if 'LINUX_KERNEL_VERSION' not in md.get('globals',{}) and any(m['name']=='LINUX_KERNEL_VERSION' for m in md['maps']):
   vals=globals_.get(key,[])
   if len(vals)!=1:raise ValueError('resolved kernel global required '+key+': '+str(vals))
   resolved['LINUX_KERNEL_VERSION']=vals[0]
  ctx=request_context(row,art,identity['verify_b_sha256'],shapes,resolved)
  cp=C/(key+'.json');cp.write_text(json.dumps(ctx,indent=2));d.update(object=str(obj),context=str(cp))
  candidates=by.get(row[2],[])
  for c in candidates:
   op=Path(c['object'])
   if not (op.exists() or Path(str(op)+'.zst').exists()):continue
   p=subprocess.run(['python3',str(T/'bsame.py'),str(op),str(obj)],stdin=subprocess.DEVNULL,capture_output=True,text=True)
   if p.returncode not in (0,1):continue
   d.update(latest_retained=c,latest_comparison=p.stdout.strip(),latest_compare_rc=p.returncode);break
  p=subprocess.run(['python3',str(T/'vindex.py'),'lookup',str(obj),str(cp)],stdin=subprocess.DEVNULL,capture_output=True,text=True)
  if p.returncode not in (0,1):raise RuntimeError(p.stdout+p.stderr)
  hit=json.loads(p.stdout);d['vindex_lookup']=hit
  if p.returncode==0:d.update(status=hit['verdict'],mode='retained-index',verifier_log=hit['log'],loaded_object=hit['object'])
  else:d.update(status='pending-load',mode='needs-load')
 dest.write_text(json.dumps(d,indent=2))
ds=[json.loads(p.read_text()) for p in D.glob('*.json')];counts=Counter(d['status'] for d in ds)
(R/'progress.json').write_text(json.dumps(dict(time=datetime.datetime.now(datetime.timezone.utc).isoformat(),total=385,generated=len(ds),counts=counts),indent=2));print(json.dumps(dict(generated=len(ds),counts=counts)),flush=True)
