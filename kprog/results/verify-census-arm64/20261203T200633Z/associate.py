from pathlib import Path
import json,tarfile,hashlib,gzip,collections
R=Path('/workspaces/kprog-raw/acensus2/acensus23');C=json.loads((R/'catalog.json').read_text());K=json.loads((R/'known.json').read_text());I=json.loads((R/'known-issues.json').read_text());done=[]
def body(p):
 return gzip.open(p,'rb').read() if str(p).endswith('.gz') else Path(p).read_bytes()
for k,v in list(I.items()):
 latest=v['latest'];lp=Path(latest['log']);root=Path('/workspaces/kprog-raw')/lp.parts[3];archive=None
 for old in K[k]:
  if old['status']==latest['status'] and body(lp)==body(old['log']):
   n=dict(old,log=str(lp),mtime=latest['mtime']);K[k].append(n);done.append(k);break
 if k in done:continue
 if root.name=='atrrange':
  phase=lp.parent.name.removesuffix('-verdicts');archive=lp.parent.parent/(phase+'-input.tar.gz')
 elif root.name in ['atrrange17','atrrange18']:
  options=list(root.glob('*input.tar.gz'));print(k.split('-post-')[-1],'archives',[str(p) for p in options]);archive=options[0] if len(options)==1 else None
 elif root.name=='atrrange22':archive=root/'input.tar.gz'
 elif root.name=='aptradd2':
  options=list(lp.parent.parent.glob('*input.tar.gz'));print(k.split('-post-')[-1],'archives',[str(p) for p in options])
 if archive and archive.exists():
  with tarfile.open(archive) as t:
   os=[m for m in t if m.isfile() and '/'+k+'/' in m.name and m.name.endswith('/trusted_arm64.bpf.o')]
   if len(os)==1:
    m=os[0];d=R/'retained-artifacts'/root.name/archive.name.removesuffix('.tar.gz')/k;d.mkdir(parents=True,exist_ok=True);p=d/'trusted_arm64.bpf.o';data=t.extractfile(m).read();p.write_bytes(data);gn=m.name.rsplit('/',1)[0]+'/gen.json';g=json.loads(t.extractfile(gn).read());(d/'gen.json').write_text(json.dumps(g)+'\n');K[k].append(dict(obj=str(p),generation=g,status=latest['status'],log=str(lp),origin=str(archive),mtime=latest['mtime'],B_sha256=hashlib.sha256(data).hexdigest()));done.append(k)
for k in done:del I[k]
(R/'known.json').write_text(json.dumps(K,indent=2)+'\n');(R/'known-issues.json').write_text(json.dumps(I,indent=2)+'\n');print('associated',len(done),'remaining',len(I),[k.split('-post-')[-1] for k in I])
