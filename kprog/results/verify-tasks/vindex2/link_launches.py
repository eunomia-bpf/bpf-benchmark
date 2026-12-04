import collections,hashlib,importlib.util,json,re,time
from pathlib import Path
D=Path('/workspaces/kprog-raw/vindex2');spec=importlib.util.spec_from_file_location('vindex','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py');v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v)
plans=json.loads((D/'launch-plans.json').read_text());U=json.loads((D/'all-unmatched.json').read_text());M={r['log']:r for r in json.loads((D/'all-matched.json').read_text())};bydir=collections.defaultdict(list)
for p in plans:bydir[p['out']].append(p)
new=[];left=[];digests={};start=time.time()
def read(p):return json.loads(Path(p).read_text())
def filehash(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
for n,r in enumerate(U):
 lp=Path(r['log']);js=lp.with_suffix('').with_suffix('.json') if lp.suffix=='.gz' else lp.with_suffix('.json');errors=[];successes={};load=read(js) if js.exists() else {}
 for plan in bydir[str(lp.parent)]:
  try:
   if not plan['binary_files']:raise ValueError('launch script lacks a retained binary checksum output')
   if load.get('retained_from'):raise ValueError('copied retained verdict; source association required')
   hashes=set();sources={}
   for name in plan['binary_files']:
    p=Path(name)
    if p.stat().st_mtime>js.stat().st_mtime+5:raise ValueError('launch binary checksum output newer than retained verdict')
    for line in p.read_text().splitlines():
     m=re.fullmatch(r'([a-f0-9]{64})\s+\*?(/\S*/verify-b)',line)
     if m:hashes.add(m[1]);sources[str(p)]=filehash(p)
   if len(hashes)!=1:raise ValueError('launch binary checksum missing or ambiguous')
   req=Path(plan['request_file']);rows=[l.split('\t') for l in req.read_text().splitlines() if l.strip()];row=next((x for x in rows if x[0]+'-'+x[2]==r['request']),None)
   if row is None:raise ValueError('request absent from launch input')
   g=Path(plan['gen'])/r['request'];gj=g/'gen.json';artp=g/'artifacts.json';generation=read(gj);art=read(artp)
   if generation['status']!='generated':raise ValueError('launch generation not retained as generated')
   if gj.stat().st_mtime>js.stat().st_mtime+5 or artp.stat().st_mtime>js.stat().st_mtime+5:raise ValueError('launch generation records newer than retained verdict')
   obj=Path(art['simulator_object'])
   if not obj.is_file() and not Path(str(obj)+'.zst').is_file():raise ValueError('launch B object absent: '+str(obj))
   md=read(row[5]);shapes=Path(plan['inner'])/(r['request']+'.json');inner=read(shapes) if shapes.exists() else {}
   if shapes.exists() and shapes.stat().st_mtime>js.stat().st_mtime+5:raise ValueError('launch inner-map shapes newer than retained verdict')
   context=v.request_context(row,art,next(iter(hashes)),inner,load.get('resolved_globals'))
   v.load_inputs(context)
   if str(obj) not in digests:digests[str(obj)]=v.digest(obj)
   key=v.identity(obj,context,digests[str(obj)])[0]
   proof=dict(plan,inputs_sha256={str(req):filehash(req),str(artp):filehash(artp),row[5]:filehash(row[5]),**sources})
   if shapes.exists():proof['inputs_sha256'][str(shapes)]=filehash(shapes)
   successes[key]=(obj,context,proof)
  except (OSError,ValueError,KeyError,StopIteration) as e:errors.append(str(e))
 if len(successes)==1:
  obj,context,proof=next(iter(successes.values()));result=v.add(obj,context,load['status'],lp,'vindex2',b_digest=digests[str(obj)])
  item=dict(log=str(lp),request=r['request'],app=context['app'],verdict=load['status'],object=str(obj),proof=proof,key=result['key']);M[str(lp)]=item;new.append(item)
 else:
  reason='multiple launch B/context keys' if successes else '; '.join(sorted(set(errors))) if errors else 'no static launch with complete arguments'
  left.append(dict(r,launch_reason=reason))
 if n%500==0:print(n,'new',len(new),'left',len(left),'seconds',round(time.time()-start),flush=True)
(D/'launch-new.json').write_text(json.dumps(new,indent=2)+'\n');(D/'all-matched.json').write_text(json.dumps(list(M.values()),indent=2)+'\n');(D/'all-unmatched.json').write_text(json.dumps(left,indent=2)+'\n');print('matched',len(M),'new launch',len(new),'remaining',len(left),flush=True);print(collections.Counter(r['launch_reason'] for r in left),flush=True)
