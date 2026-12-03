from pathlib import Path
import json,hashlib,runpy,sys,tarfile
R=Path('/workspaces/kprog-raw/acensus2/acensus23')
def filter_waiting(waiting,state,jobs):
 argv=sys.argv[:];sys.argv=['bsame.py','--digest'];canon=runpy.run_path('/workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py')['canon'];sys.argv=argv
 req=json.loads((R/'all-requests.json').read_text());entries=json.loads((R/'cross-index.json').read_text());registry={}
 def context(k):
  row=req[k];md=json.loads(Path(row[5]).read_text());p=Path('/workspaces/kprog-raw/verify-arm64-20261202/inner')/(k+'.json');return hashlib.sha256(json.dumps(dict(prog_type=md['prog_type'],maps=md['maps'],globals=md.get('globals',{}),attach=row[7:9],inner=json.loads(p.read_text()) if p.exists() else {}),sort_keys=True).encode()).hexdigest()
 for e in entries:registry[(e['digest'],e['context'])]=e
 for j in jobs:
  for k in j['keys']:
   s=state[k];p=R/'gen'/k/'trusted_arm64.bpf.o';dg=canon(str(p))[0];key=(dg,context(k));v=None;log=R/'results'/j['phase']/(k+'.log.gz');result=log.with_name(k+'.json')
   if result.exists():v=json.loads(result.read_text())
   else:
    archive=R/(j['phase']+'-result.tar.gz')
    if archive.exists():
     with tarfile.open(archive) as t:v=json.loads(t.extractfile(k+'.json').read())
   registry[key]=dict(key=k,obj=str(p),generation=s['generation'],status=v['status'] if v else 'pending',log=str(log),origin=j['phase'],B_sha256=s['new_B_sha256'],mtime=s['timestamp'],digest=dg,context=key[1])
 allowed=[]
 for k in waiting:
  s=state[k];p=R/'gen'/k/'trusted_arm64.bpf.o';dg=canon(str(p))[0];ct=context(k);e=registry.get((dg,ct))
  if e:
   if e['status']=='pending':s['state']='pending-equivalent-load';s['equivalent_request']=e['key']
   else:
    s['state']='same-cross-request';s['retained']=e;s['comparison']='same '+dg;s['cross_request']=e['key'];s['loader_context_digest']=ct
   print('cross reuse',k.split('-post-')[-1],s['state'],e['key'].split('-post-')[-1],flush=True)
  else:
   allowed.append(k);registry[(dg,ct)]=dict(key=k,status='pending')
 return allowed
