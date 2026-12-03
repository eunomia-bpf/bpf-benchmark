from pathlib import Path
import json,tarfile,hashlib,subprocess,runpy,sys,collections
R=Path('/workspaces/kprog-raw/acensus2/acensus23');P=R.parent/'acensus22';C=json.loads((R/'catalog.json').read_text());K=json.loads((R/'known.json').read_text());B=json.loads((P/'before.json').read_text());req={x.split('\t')[0]+'-'+x.split('\t')[2]:x.split('\t') for x in (Path('/workspaces/repository/kprog/results/verify-baseline-arm64-20261202/requests.tsv').read_text().splitlines())} if Path('/workspaces/repository/kprog/results/verify-baseline-arm64-20261202/requests.tsv').exists() else {}
# The full request table is retained in the earlier census raw directory.
if len(req)!=325:
 for p in [Path('/workspaces/kprog-raw/verify-arm64-20261202/requests.tsv'),R.parent/'requests.tsv']:
  if p.exists():
   rs={x.split('\t')[0]+'-'+x.split('\t')[2]:x.split('\t') for x in p.read_text().splitlines()}
   if len(rs)>=325:req=rs;break
req={r['key']:req[r['key']] for r in C['before']};assert len(req)==325,len(req)
def read(p):
 p=Path(p);return p.read_bytes() if p.exists() else subprocess.check_output(['zstd','-dcq',str(p)+'.zst'],stdin=subprocess.DEVNULL)
for row in C['before']:
 k=row['key']
 if k in K:continue
 ident=B['identities'][k];options=[Path(ident['records_dir'])/'trusted_arm64.bpf.o',R.parent/'gen'/k/'trusted_arm64.bpf.o'];obj=None;g=ident['generation']
 for p in options:
  if (p.exists() or Path(str(p)+'.zst').exists()) and hashlib.sha256(read(p)).hexdigest()==row['B_sha256']:obj=p;break
 if obj is None:
  for cg in C['generations'].get(k,[]):
   if hashlib.sha256(read(cg['path'])).hexdigest()==row['B_sha256']:obj=Path(cg['path']);g=cg['generation'];break
 if obj is None:
  a=R.parent/(row['phase']+'-input.tar.gz')
  if not a.exists():continue
  with tarfile.open(a) as t:
   members=[m for m in t if m.isfile() and '/'+k+'/' in m.name and m.name.endswith('/trusted_arm64.bpf.o')]
   if not members:continue
   m=members[0];data=t.extractfile(m).read();assert hashlib.sha256(data).hexdigest()==row['B_sha256'];d=R/'retained-artifacts'/'census'/row['phase']/k;d.mkdir(parents=True,exist_ok=True);obj=d/'trusted_arm64.bpf.o';obj.write_bytes(data);g=json.loads(t.extractfile(m.name.rsplit('/',1)[0]+'/gen.json').read());(d/'gen.json').write_text(json.dumps(g)+'\n')
 K[k]=[dict(obj=str(obj),generation=g,status=row['status'],log=row['log'],origin='census-'+row['phase'],mtime=Path(row['log']).stat().st_mtime,B_sha256=row['B_sha256'])]
sys.argv=['bsame.py','--digest'];canon=runpy.run_path('/workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py')['canon'];cache={};entries=[]
def context(k):
 row=req[k];md=json.loads(Path(row[5]).read_text());inner=Path('/workspaces/kprog-raw/verify-arm64-20261202/inner')/(k+'.json');return hashlib.sha256(json.dumps(dict(prog_type=md['prog_type'],maps=md['maps'],globals=md.get('globals',{}),attach=row[7:9],inner=json.loads(inner.read_text()) if inner.exists() else {}),sort_keys=True).encode()).hexdigest()
for k,known in K.items():
 for v in known:
  p=v['obj']
  if p not in cache:cache[p]=canon(p)[0]
  entries.append(dict(key=k,digest=cache[p],context=context(k),**v))
(R/'cross-index.json').write_text(json.dumps(entries,indent=2)+'\n');(R/'all-requests.json').write_text(json.dumps(req,indent=2)+'\n');print('cross index requests',len(K),'B records',len(entries),'canonical identities',len(set(e['digest'] for e in entries)))
