from pathlib import Path
import json,tarfile,subprocess,hashlib,sys,time
R=Path('/workspaces/kprog-raw/acensus13');W=Path('/workspaces');OLD=W/'kprog-raw/acensus2'
rows=[r.split('\t') for r in (R/'requests.tsv').read_text().splitlines()]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
saved=json.loads((R/'fresh-identity.json').read_text()) if (R/'fresh-identity.json').exists() else {}
programs=saved.get('per_program',{});allfiles=saved.get('files',{});prefix=sys.argv[1]
def ready(r):
 k=r[0]+'-'+r[2];p=R/'gen'/k/'gen.json'
 if k in programs or not p.exists() or time.time()-p.stat().st_mtime<3:return False
 g=json.loads(p.read_text());return g['status']=='generated' and 'source_commit_end' in g
rows=[r for r in rows if ready(r)]
retained=json.loads((R/'start-load-index.json').read_text())
unchanged=[]
for r in rows:
 k=r[0]+'-'+r[2]
 if sha(R/'gen'/k/'trusted_arm64.bpf.o')==retained.get(k,{}).get('B_sha256'):
  unchanged.append(k)
(R/'unchanged-B.json').write_text(json.dumps(unchanged)+'\n')
rows=[r for r in rows if r[0]+'-'+r[2] not in unchanged]
if not rows:raise RuntimeError('no unassigned completed B')

for r in rows:
 k=r[0]+'-'+r[2];d=R/'gen'/k;g=json.loads((d/'gen.json').read_text())
 if g['status']!='generated':raise RuntimeError(k+' '+g['status'])
 if g['source_commit']!=g['source_commit_end'] or g['source_diff']!=g['source_diff_end']:print('SOURCE_CHANGED',k,flush=True)
 programs[k]=dict(key=k,generation=g,cache=json.loads((d/'cache.json').read_text()),B_sha256=sha(d/'trusted_arm64.bpf.o'),proof_sha256=sha(d/'trusted_arm64.proof.o'),native_sha256=sha(Path(r[4])),metadata_sha256=sha(Path(r[5])),records_dir=str(d))
verify_commit=subprocess.check_output(['git','log','-1','--format=%H','--','kprog/verify'],text=True).strip()
for suffix,batch in [('a',rows[::2]),('b',rows[1::2])]:
 phase=prefix+'-'+suffix;req=R/(phase+'.tsv');req.write_text(''.join('\t'.join(r)+'\n' for r in batch))
 files={req,W/'repository/kprog/verify/verify_guest.py',W/'kprog-raw/verify-arm64-20261202/bin/verify-b'}
 for r in batch:
  k=r[0]+'-'+r[2];files.update((R/'gen'/k).glob('*'));files.update((Path(r[4]),Path(r[5])))
  inner=W/'kprog-raw/verify-arm64-20261202/inner'/(k+'.json')
  if inner.exists():files.add(inner);programs[k]['inner_sha256']=sha(inner)
  programs[k]['phase']=phase;programs[k]['verify_commit']=verify_commit
 with tarfile.open(R/(phase+'-input.tar.gz'),'w:gz') as t:
  for p in sorted(files):
   if p.is_file():t.add(p,arcname=str(p.relative_to(W)),recursive=False);allfiles[str(p)]=sha(p)
 link=OLD/(phase+'-input.tar.gz');link.symlink_to(R/(phase+'-input.tar.gz'))
 print('PACKED',phase,len(batch),(R/(phase+'-input.tar.gz')).stat().st_size,flush=True)
(R/'fresh-identity.json').write_text(json.dumps(dict(verify_commit=verify_commit,per_program=programs,files=allfiles),indent=2)+'\n')
