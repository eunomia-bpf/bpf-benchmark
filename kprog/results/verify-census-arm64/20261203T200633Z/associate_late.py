from pathlib import Path
import json,tarfile,hashlib,gzip
R=Path('/workspaces/kprog-raw/acensus2/acensus23');I=json.loads((R/'known-issues.json').read_text());K=json.loads((R/'known.json').read_text());done=[]
for k,issue in I.items():
 v=issue['latest']
 for e in K[k]:
  gp=Path(e['obj']).with_name('gen.json')
  if gp.exists() and gp.stat().st_mtime>v['mtime'] and 'verify-tasks/aframe25/' in e['origin']:
   print('later retained task generation',k.split('-post-')[-1]);done.append(k);break
 if k in done:continue
 if k.endswith('post-BaOvv0'):
  p=Path('/workspaces/repository/kprog/results/verify-tasks/atrrange23/manifest23.json');m=json.loads(p.read_text());name=next(n for n in m['sha256'] if k+'/trusted_arm64.bpf.o' in n);o=Path(name)
  if o.exists():data=o.read_bytes()
  elif Path(str(o)+'.zst').exists():
   import subprocess
   data=subprocess.check_output(['zstd','-dcq',str(o)+'.zst'],stdin=subprocess.DEVNULL)
  else:continue
  assert hashlib.sha256(data).hexdigest()==m['sha256'][name];g=m['generations']['post-BaOvv0'];K[k].append(dict(obj=str(o),generation=g,status=v['status'],log=v['log'],origin=str(p),mtime=v['mtime'],B_sha256=m['sha256'][name]));done.append(k)
 if k.endswith('post-TNNfTY'):
  base=Path('/workspaces/kprog-raw/aframe22/aframe26');a=None
  for batch in ['batch-001','batch-501']:
   with tarfile.open(base/(batch+'-result.tar.gz')) as t:
    log=next(mm for mm in t if mm.name.endswith(k+'.log.gz'));raw=t.extractfile(log).read()
    if gzip.decompress(raw)==gzip.open(v['log'],'rb').read():a=base/(batch+'.tar.gz');break
  if a is None:continue
  with tarfile.open(a) as t:
   mm=next(mm for mm in t if '/'+k+'/' in mm.name and mm.name.endswith('/trusted_arm64.bpf.o'));data=t.extractfile(mm).read();g=json.loads(t.extractfile(mm.name.rsplit('/',1)[0]+'/gen.json').read());d=R/'retained-artifacts'/'aframe26-live'/k;d.mkdir(parents=True,exist_ok=True);o=d/'trusted_arm64.bpf.o';o.write_bytes(data);(d/'gen.json').write_text(json.dumps(g)+'\n');K[k].append(dict(obj=str(o),generation=g,status=v['status'],log=v['log'],origin=str(a),mtime=v['mtime'],B_sha256=hashlib.sha256(data).hexdigest()));done.append(k)
for k in done:del I[k]
(R/'known.json').write_text(json.dumps(K,indent=2)+'\n');(R/'known-issues.json').write_text(json.dumps(I,indent=2)+'\n');print('late associated',len(done),'remaining',[k.split('-post-')[-1] for k in I])
