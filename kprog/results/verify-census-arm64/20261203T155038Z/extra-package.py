from pathlib import Path
import hashlib,json,tarfile,io
R=Path('/workspaces/kprog-raw/acensus2');D=R/'acensus21/extra';D.mkdir(exist_ok=True)
posts={'post-OS7OZf','post-TtXbCt','post-VIIGQX','post-xQk7Ho'};files={};rows=[];old={}
for phase in ['batch012','batch108','batch109']:
 old[phase]=json.loads((R/(phase+'-identity.json')).read_text())
 with tarfile.open(R/(phase+'-input.tar.gz')) as t:
  for m in t.getmembers():
   if not m.isfile():continue
   if m.name.endswith(phase+'.tsv'):
    for line in t.extractfile(m).read().decode().splitlines():
     if line.split('\t')[2] in posts:rows.append(line)
  selected=[r.split('\t') for r in rows if r.split('\t')[2] in old[phase].get('per_program',{})] # select files by post below
  for m in t.getmembers():
   if not m.isfile():continue
   if any(post in m.name for post in posts):
    data=t.extractfile(m).read()
    if m.name in files:assert files[m.name][0]==data,m.name
    files[m.name]=(data,m.mode)
assert len(rows)==4 and len(set(r.split('\t')[2] for r in rows))==4
files['repository/kprog/verify/verify_guest.py']=(Path('/workspaces/repository/kprog/verify/verify_guest.py').read_bytes(),0o644)
files['kprog-raw/verify-arm64-20261202/bin/verify-b']=(Path('/workspaces/kprog-raw/azcopy4/bin/verify-b').read_bytes(),0o755)
prefix='kprog-raw/acensus2/acensus21/extra'
files[prefix+'/candidate.tsv']=(('\n'.join(rows)+'\n').encode(),0o644)
source=Path('/workspaces/kprog-raw/azcopy4/load.py').read_text()
source=source.replace('/home/yunwei37/kprog-verify/azcopy4','/home/yunwei37/kprog-verify/acensus2/acensus21/extra')
source=source.replace('/workspaces/kprog-raw/azcopy4','/workspaces/'+prefix)
source=source.replace('VERIFY_B=/workspaces/'+prefix+'/bin/verify-b','VERIFY_B=/workspaces/kprog-raw/verify-arm64-20261202/bin/verify-b')
source=source.replace('/workspaces/'+prefix+'/verify_guest.py','/workspaces/repository/kprog/verify/verify_guest.py')
source=source.replace('/workspaces/'+prefix+'/gen','/workspaces/kprog-raw/acensus2/gen')
source=source.replace("WS/'kprog-raw/azcopy4/verify_guest.py'","WS/'repository/kprog/verify/verify_guest.py'")
source=source.replace("WS/'kprog-raw/azcopy4'","WS/'"+prefix+"'")
source=source.replace("p.chmod(m.mode)","p.chmod(m.mode)\n manifest=json.loads((WS/'"+prefix+"/input-identity.json').read_text())\n for name,h in manifest['files'].items():assert hashlib.sha256((WS/name).read_bytes()).hexdigest()==h,name")
source=source.replace("'phase':phase,'request_count'", "'verify_b_sha256':hashlib.sha256((WS/'kprog-raw/verify-arm64-20261202/bin/verify-b').read_bytes()).hexdigest(),'input_archive_sha256':hashlib.sha256(a.read_bytes()).hexdigest(),'verified_members':len(manifest['files']),'phase':phase,'request_count'")
source=source.replace("(D/'complete').write_text('0\n')", "data=(D/'candidate-result.tar.gz').read_bytes()\nr=urllib.request.urlopen(urllib.request.Request('http://10.42.1.20:18942/acensus2/acensus21-extra-result.tar.gz',data=data,method='POST'),timeout=120)\nassert r.status==200\n(D/'complete').write_text('0\n')")
files[prefix+'/load.py']=(source.encode(),0o644);(D/'load.py').write_text(source)
identity=dict(prior_batches=old,files={k:hashlib.sha256(v[0]).hexdigest() for k,v in files.items()})
for row in rows:
 fields=row.split('\t');key=fields[0]+'-'+fields[2]
 matches=[d['per_program'][key] for d in old.values() if key in d.get('per_program',{})]
 assert len(matches)==1,key
 assert matches[0]['B_sha256']==identity['files']['kprog-raw/acensus2/gen/'+key+'/trusted_arm64.bpf.o'],key
(D/'input-identity.json').write_text(json.dumps(identity,indent=2)+'\n')
files[prefix+'/input-identity.json']=((D/'input-identity.json').read_bytes(),0o644)
with tarfile.open(R/'acensus21-extra-input.tar.gz','w:gz') as t:
 for name,(data,mode) in sorted(files.items()):
  m=tarfile.TarInfo(name);m.size=len(data);m.mode=mode;t.addfile(m,io.BytesIO(data))
print('files',len(files),'requests',len(rows),'archive',(R/'acensus21-extra-input.tar.gz').stat().st_size)
