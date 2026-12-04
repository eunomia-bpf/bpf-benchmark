from pathlib import Path
import sys,os,json,subprocess,hashlib,tarfile,csv,fcntl
R=Path('/workspaces/kprog-raw/xspill');W=Path('/var/tmp/kprog-worktrees/kprog-xspill')
sys.path.insert(0,'/workspaces/.agent-state/kprog-lanes/coordinator/tools');from vindex import request_context,read_rows,INDEX
arch=sys.argv[1];gen=Path(sys.argv[2]);req=R/('requests-'+arch+'.tsv');out=R/('verdicts-'+arch+('-'+sys.argv[3] if len(sys.argv)>3 else ''));inner=out/'inner'
subprocess.run(['python3',str(W/'kprog/verify/inner_shapes.py'),str(req),str(inner)],check=True,stdin=subprocess.DEVNULL,capture_output=True)
binary=Path('/workspaces/kprog-raw/verify-arm64-20261202/bin/verify-b' if arch=='arm64' else '/workspaces/kprog-raw/verify-separate-20261201/bin/verify-b')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
base=json.loads((R/'baselines.json').read_text());xb=json.loads(Path('/workspaces/kprog-raw/xframe17/retained-index.json').read_text())
csv.field_size_limit(sys.maxsize)
with INDEX.open() as f:
 fcntl.flock(f,fcntl.LOCK_SH);indexed=read_rows(f)
ready=[];results=[];files={};packbase=Path('kprog-raw/xspill')
stage=R/('transfer-'+arch);stage.mkdir(exist_ok=True)
def file(src,dst):files[str(dst)]=Path(src)
def data(text,dst):
 p=stage/dst;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(text);file(p,dst)
for l in req.read_text().splitlines():
 row=l.split('\t');post=row[2];key=row[0]+'-'+post;d=gen/key;obj=d/('trusted_'+arch+'.bpf.o')
 if not (d/'gen.json').exists():results.append(dict(post=post,mode='pending'));continue
 g=json.loads((d/'gen.json').read_text())
 if g['status']!='generated':results.append(dict(post=post,mode='generation-error',error=g.get('error')));continue
 old=next((x for x in base if x['post']==post),None)
 if not old:
  choices=sorted([x for x in xb if x['post']==post],key=lambda x:x['mtime'])
  if choices:
   o=choices[-1];old=dict(object=o['object'],log=o['verifier_log'],verdict=o['status'])
 recent=[x for x in indexed if x['request']==post or x['request'].endswith('-'+post)]
 if recent:old=max(recent,key=lambda x:x['time'])
 comparison='no retained object'
 if old:
  p=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py',old['object'],str(obj)],capture_output=True,text=True,stdin=subprocess.DEVNULL)
  if p.returncode:raise RuntimeError(p.stderr)
  comparison=p.stdout.strip()
 art=json.loads((d/'artifacts.json').read_text());shapes=json.loads((inner/(key+'.json')).read_text()) if (inner/(key+'.json')).exists() else {}
 context=request_context(row,art,sha(binary),shapes)
 cp=R/(post+'-'+arch+'-context.json');cp.write_text(json.dumps(context,indent=2)+'\n')
 p=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py','lookup',str(obj),str(cp)],capture_output=True,text=True,stdin=subprocess.DEVNULL)
 if p.returncode not in [0,1]:raise RuntimeError(p.stderr)
 rec=dict(post=post,app=row[1],key=key,object=str(obj),comparison=comparison,old=old,context=str(cp),lookup_rc=p.returncode,lookup=p.stdout.strip(),verify_b_sha256=sha(binary))
 if comparison.startswith('same ') and old:
  rec.update(mode='retained-same',status=old['verdict'],log=old['log'])
 elif p.returncode==0:
  prior=json.loads(p.stdout);rec.update(mode='retained-index',status=prior['verdict'],log=prior['log'])
 else:
  rec.update(mode='first-load')
  ready.append(row)
  dest=packbase/('load-gen-'+arch)/key
  for name in ['trusted_'+arch+'.bpf.o','trusted_'+arch+'.proof.o','gen.json']:file(d/name,dest/name)
  art['native_proof_object']='/workspaces/'+str(dest/('trusted_'+arch+'.proof.o'));art['simulator_object']='/workspaces/'+str(dest/('trusted_'+arch+'.bpf.o'))
  data(json.dumps(art),dest/'artifacts.json')
  for raw in row[4:6]:file(raw,Path(raw).relative_to('/workspaces'))
  ip=inner/(key+'.json')
  if ip.exists():file(ip,packbase/('load-inner-'+arch)/(key+'.json'))
 results.append(rec)
(R/('load-plan-'+arch+'.json')).write_text(json.dumps(results,indent=2)+'\n')
loadreq=R/('load-'+arch+'.tsv');loadreq.write_text(''.join('\t'.join(row)+'\n' for row in ready))
if ready:
 file(W/'kprog/verify/verify_guest.py',packbase/'verify-guest.py');file(binary,binary.relative_to('/workspaces'));file(loadreq,packbase/loadreq.name)
 manifest={dest:sha(p) for dest,p in files.items()}
 data(json.dumps(manifest,indent=2)+'\n',packbase/('input-manifest-'+arch+'.json'))
 if arch=='arm64':
  with tarfile.open(R/'input-arm64.tar.gz','w:gz',dereference=True) as t:
   for dest,p in files.items():t.add(p,arcname=dest,recursive=False)
 else:
  # The x86 guest reads regular files already on the PVC.
  for dest,p in files.items():
   target=Path('/workspaces')/dest
   if target.resolve()!=p.resolve():target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(p.read_bytes());target.chmod(p.stat().st_mode&0o777)
print(arch,'loads',len(ready),'retained',sum(x['mode'].startswith('retained') for x in results),flush=True)
