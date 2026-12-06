from pathlib import Path
import json,hashlib,tarfile,io,subprocess
R=Path('/workspaces/kprog-raw/atetframe83');W=Path('/workspaces/repository');phase='atetframe83-001'
assert (R/'claim.rc').read_text().strip()=='1'
row=(R/'requests.tsv').read_text().splitlines()[0].split('\t');key=row[0]+'-'+row[2];G=Path('/workspaces/kprog-raw/atetframe81/gen')/key
files={}
def add(p,name=None):
 p=Path(p);files[name or str(p.relative_to('/workspaces'))]=(p.read_bytes(),0o755 if p.name=='verify-b' else 0o644)
for n in ['gen.json','artifacts.json','trusted_arm64.bpf.o','trusted_arm64.proof.o']:add(G/n)
for p in row[4:6]:add(p)
add(Path('/workspaces/kprog-raw/verify-arm64-20261202/inner')/(key+'.json'))
req=R/(phase+'.tsv');req.write_text((R/'requests.tsv').read_text());add(req)
add(W/'kprog/verify/verify_guest.py');add('/workspaces/kprog-raw/verify-arm64-20261202/bin/verify-b')
blob=subprocess.check_output(['git','-C',str(W),'show','21c6bd440b:kprog/verify/verify_guest.py']);assert blob==(W/'kprog/verify/verify_guest.py').read_bytes()
ident=dict(phase=phase,keys=[key],source_commit='21c6bd440b956998cbc496a6c212bbba45f929ec',verify_commit=subprocess.check_output(['git','-C',str(W),'log','-1','--format=%H','21c6bd440b','--','kprog/verify']).decode().strip(),files={n:hashlib.sha256(d).hexdigest() for n,(d,m) in files.items()})
ip=R/(phase+'-identity.json');ip.write_text(json.dumps(ident,indent=2)+'\n');add(ip)
with tarfile.open(R/(phase+'-input.tar.gz'),'w:gz') as t:
 for name,(data,mode) in files.items():
  m=tarfile.TarInfo(name);m.size=len(data);m.mode=mode;t.addfile(m,io.BytesIO(data))
(R/'jobs.json').write_text(json.dumps([dict(phase=phase,keys=[key],host=1)]));(R/'schedule.done').write_text('complete\n')
for name in ['load.py','server.py']:
 s=(Path('/workspaces/kprog-raw/atetframe70')/name).read_text().replace('atetframe70','atetframe83').replace('19570','19683')
 if name=='load.py':
  s=s.replace("'/gen '+out", "'/gen '+out")
  s=s.replace("+PREFIX+'/gen '","+'kprog-raw/atetframe81/gen '")
  anchor="manifest=json.loads((WS/PREFIX/(phase+'-identity.json')).read_text())"
  s=s.replace(anchor,anchor+"\n assert sha(W/'Image')=='0977c4b227eaacd85b5a1b58f7eb586d2858670210a1485831e374e806887265', 'target image identity'")
 (R/name).write_text(s)
print('packaged',len(files),'members;',ident['verify_commit'],'verification source')
