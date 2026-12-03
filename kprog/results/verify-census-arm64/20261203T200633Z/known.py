from pathlib import Path
import json,csv,tarfile,hashlib,subprocess,collections,re
R=Path('/workspaces/kprog-raw/acensus2/acensus23');P=R.parent/'acensus22';ROOT=Path('/workspaces/repository');C=json.loads((R/'catalog.json').read_text());before={r['key']:r for r in C['before']};B=json.loads((P/'before.json').read_text());selected=B['selected'];known=collections.defaultdict(list);issues={}
def h(p):return hashlib.sha256(Path(p).read_bytes() if Path(p).exists() else subprocess.check_output(['zstd','-dcq',str(p)+'.zst'],stdin=subprocess.DEVNULL)).hexdigest()
def exists(p):return Path(p).exists() or Path(str(p)+'.zst').exists()
def add(k,p,g,v,origin):
 assert g['run']+'-'+g['post']==k,(k,g)
 known[k].append(dict(obj=str(p),generation=g,status=v['status'],log=v['log'],origin=origin,mtime=v.get('mtime',Path(v['log']).stat().st_mtime),B_sha256=h(p)))
def archive(a,k,v):
 if not a.exists():return False
 d=R/'retained-artifacts'/a.parent.name/a.name.removesuffix('.tar.gz')/k;d.mkdir(parents=True,exist_ok=True)
 with tarfile.open(a) as t:
  members=[m for m in t if m.isfile() and '/'+k+'/' in m.name and m.name.endswith('/trusted_arm64.bpf.o')]
  if not members:return False
  contents={hashlib.sha256(t.extractfile(m).read()).hexdigest():m for m in members}
  if len(contents)!=1:return False
  m=next(iter(contents.values()));o=d/'trusted_arm64.bpf.o';o.write_bytes(t.extractfile(m).read());gn=m.name.rsplit('/',1)[0]+'/gen.json';g=json.loads(t.extractfile(gn).read());(d/'gen.json').write_text(json.dumps(g)+'\n')
 add(k,o,g,v,str(a));return True
for k in selected:
 row=before[k];v=dict(status=row['status'],log=row['log']);g=None
 if row['phase'].startswith('acensus22-'):
  archive(P/(row['phase']+'-input.tar.gz'),k,v)
 else:
  orig=B['identities'][k];p=Path(orig['records_dir'])/'trusted_arm64.bpf.o'
  if not exists(p):p=R.parent/'gen'/k/'trusted_arm64.bpf.o'
  if exists(p) and h(p)==row['B_sha256']:add(k,p,orig['generation'],v,'census')
  else:archive(R.parent/(row['phase']+'-input.tar.gz'),k,v)
 # Task table bindings are stronger than directory timestamps or copied receipt logs.
 for t in C['tables']:
  if t['post']!=row['post'] or not t['log'] or not Path(t['log']).exists():continue
  r=t['row'];gs=C['generations'].get(k,[]);p=None
  if r.get('source_directory'):p=Path(r['source_directory'])/'trusted_arm64.bpf.o'
  elif t['task'] in ['aframe25','aframe23']:
   p=Path('/workspaces/kprog-raw/aframe22')/('gen-entry' if t['task']=='aframe25' else 'gen-noinit')/k/'trusted_arm64.bpf.o'
  elif t['task']=='arange':p=Path('/workspaces/kprog-raw/arange')/('iteration2/gen' if '/iteration2/' in t['log'] else 'candidate' if '/candidate-verdicts/' in t['log'] else 'current')/k/'trusted_arm64.bpf.o'
  if not p and r.get('B_sha256'):
   matches=[g for g in gs if h(g['path'])==r['B_sha256']]
   if matches:p=Path(matches[0]['path'])
  if p and exists(p) and p.with_name('gen.json').exists():
   if r.get('B_sha256'):assert h(p)==r['B_sha256'],t
   add(k,p,json.loads(p.with_name('gen.json').read_text()),dict(status=t['status'],log=t['log']),str(ROOT/'kprog/results/verify-tasks'/t['task']/'README.md'))
 vs=C['verdicts'].get(k,[])
 if vs:
  v=max(vs,key=lambda v:v['mtime']);lp=Path(v['log']);root=Path('/workspaces/kprog-raw')/lp.parts[3];phase=lp.parent.name.removesuffix('-verdicts');found=False
  if lp.parent.name.endswith('-verdicts'):found=archive(root/(phase+'-input.tar.gz'),k,v)
  if not found:
   # Unique same-task generation, or explicit later aframe generation directory.
   gs=[g for g in C['generations'].get(k,[]) if Path(g['path']).parts[3]==root.name and '/attempt-' not in g['path']]
   if '/aframe26/' in v['log']:gs=[g for g in gs if '/aframe26/gen-live/' in g['path'] or '/aframe26/gen/' in g['path']]
   if root.name=='aloop':gs=[g for g in gs if '/counted-and/' in g['path']]
   if len(gs)==1:add(k,gs[0]['path'],gs[0]['generation'],v,'raw-'+root.name);found=True
  if not found and not any(x['log']==v['log'] for x in known[k]):issues[k]=dict(latest=v,reason='latest retained result B association pending')
 if not known[k]:issues[k]=dict(reason='retained B unavailable')
(R/'known.json').write_text(json.dumps(known,indent=2)+'\n');(R/'known-issues.json').write_text(json.dumps(issues,indent=2)+'\n')
print('selected',len(selected),'known',len(known),'objects',sum(map(len,known.values())),'latest unresolved',len(issues));print(collections.Counter(v.get('latest',{}).get('log','').split('/')[3] if v.get('latest') else v['reason'] for v in issues.values()))
