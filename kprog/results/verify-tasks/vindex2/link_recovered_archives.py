import collections,hashlib,importlib.util,json,re,time
from pathlib import Path
D=Path('/workspaces/kprog-raw/vindex2');O=Path('/workspaces/kprog-raw/vindex')
spec=importlib.util.spec_from_file_location('vindex','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py');v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v)
S=json.loads((O/'scout.json').read_text());A=json.loads((D/'archive-records-expanded.json').read_text());U=json.loads((D/'all-unmatched.json').read_text())
M={r['log']:r for r in json.loads((D/'all-matched.json').read_text())}
M.update({r['log']:r for r in json.loads((D/'matched.json').read_text())})
byhash={a['archive_sha']:a for a in A};bydir=collections.defaultdict(list);byphase=collections.defaultdict(list)
for a in A:
 p=Path(a['archive']);bydir[str(p.parent)].append(a);phase=p.name.removesuffix('.tar.gz').removesuffix('-input');byphase[(str(p.parent),phase)].append(a)
identities=collections.defaultdict(list)
for p,data in S['identities'].items():identities[str(Path(p).parent)].append((p,data))
left=[];new=[];digests={};start=time.time()
for n,r in enumerate(U):
 if r['log'] in M:continue
 lp=Path(r['log']);key=r['request'];phase=lp.parent.name.removesuffix('-verdicts');phases={phase}
 if phase=='verdicts':phases.update(('input','candidate'))
 if phase.endswith('-first'):phases.add(phase.removesuffix('-first'))
 options={};proofs={}
 # Exact input checksums or phase-named archives in the original load directory.
 for directory in (lp.parent,lp.parent.parent):
  for mp,md in identities[str(directory)]:
   mn=Path(mp).name
   applies=directory==lp.parent or any(mn in (p+'-identity.json',p+'-manifest.json',p+'-input-identity.json') for p in phases)
   if phase=='verdicts' and mn in ('identity.json','manifest.json','input-identity.json','source-identity.json'):applies=True
   if not applies:continue
   for field in ('input_archive_sha256','input_tar_sha256','input_sha256'):
    h=md.get(field)
    if h in byhash:options[h]=byhash[h];proofs[h]=mp+':'+field
  for p in phases:
   for a in byphase.get((str(directory),p),()):options[a['archive_sha']]=a;proofs[a['archive_sha']]='phase '+p
 if 'input-records' in lp.parts:
  pos=lp.parts.index('input-records')
  for a in byphase.get((str(Path(*lp.parts[:pos])),lp.parts[pos+1]),()):options[a['archive_sha']]=a;proofs[a['archive_sha']]='input-records phase'
 if lp.parent.parent.name=='results':
  for a in byphase.get((str(lp.parent.parent.parent),lp.parent.name),()):options[a['archive_sha']]=a;proofs[a['archive_sha']]='results phase'
 js=lp.with_suffix('').with_suffix('.json') if lp.suffix=='.gz' else lp.with_suffix('.json')
 if not js.exists():left.append(dict(r,remaining_reason='load JSON missing'));continue
 load=json.loads(js.read_text())
 if load.get('retained_from'):left.append(dict(r,remaining_reason='retained verdict copy; source association required'));continue
 successes={};errors=[];candidates=0
 for h,a in options.items():
  for b in a['records']:
   if b['key']!=key:continue
   candidates+=1;context=dict(b['context']);context['globals']=dict(context['globals'],**load.get('resolved_globals',{}))
   try:
    v.load_inputs(context);obj=b['object']
    if obj not in digests:digests[obj]=v.digest(obj)
    identity=v.identity(obj,context,digests[obj])[0]
    successes[identity]=(a,b,context,proofs[h])
   except (OSError,ValueError,KeyError) as e:errors.append(str(e))
 if len(successes)==1:
  a,b,context,proof=next(iter(successes.values()));result=v.add(b['object'],context,load['status'],lp,'vindex2',b_digest=digests[b['object']])
  item=dict(log=str(lp),request=key,app=context['app'],verdict=load['status'],object=b['object'],proof=a['archive'],association=proof,archive_sha=a['archive_sha'],key=result['key'])
  M[str(lp)]=item;new.append(item)
 else:
  reason='multiple archived B/context keys' if successes else '; '.join(sorted(set(errors))) if errors else 'no matching request in phase archives' if options else 'no phase archive or recorded input checksum'
  left.append(dict(r,remaining_reason=reason))
 if n%500==0:print(n,'new',len(new),'left',len(left),'seconds',round(time.time()-start),flush=True)
(D/'archive-recovered-new.json').write_text(json.dumps(new,indent=2)+'\n');(D/'all-matched.json').write_text(json.dumps(list(M.values()),indent=2)+'\n');(D/'all-unmatched.json').write_text(json.dumps(left,indent=2)+'\n')
print('matched',len(M),'new archive',len(new),'remaining',len(left),'seconds',round(time.time()-start),flush=True)
print(collections.Counter(r['remaining_reason'] for r in left),flush=True)
