from pathlib import Path
import sys,json,subprocess,hashlib,tarfile,io
R=Path('/workspaces/kprog-raw/achain16');W=Path('/var/tmp/kprog-worktrees/kprog-achain16')
T=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools');sys.path.insert(0,str(T))
from vindex import request_context
row=(R/'request.tsv').read_text().rstrip('\n').split('\t');key=row[0]+'-'+row[2]
d=R/'generated'/key;g=json.loads((d/'gen.json').read_text());assert g['status']=='generated',g
b=d/'trusted_arm64.bpf.o';old=json.loads(Path('/workspaces/kprog-raw/achain15/achain15-record.json').read_text());ctx0=json.loads(Path(old['context']).read_text())
binary=Path('/workspaces/kprog-raw/verify-arm64-20261202/bin/verify-b')
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
ctx=request_context(row,json.loads((d/'artifacts.json').read_text()),sha(binary),ctx0['inner_shapes'],ctx0['globals'])
cp=R/'achain16-context.json';cp.write_text(json.dumps(ctx,indent=2)+'\n')
comparison=subprocess.run(['python3',str(T/'bsame.py'),old['B'],str(b)],capture_output=True,text=True,check=True).stdout.strip()
rec=dict(request=key,source_commit=g['source_commit'],verify_commit=subprocess.check_output(['git','-C',str(W),'rev-parse','HEAD']).decode().strip(),B=str(b),B_sha256=sha(b),context=str(cp),comparison=comparison,previous=old['B'])
if comparison.startswith('same'):
 rec.update(status=old['status'],claim_rc=0,reused=True);(R/'achain16-record.json').write_text(json.dumps(rec,indent=2)+'\n');print(comparison,'retained',old['status']);sys.exit(0)
if not (R/'achain16-record.json').exists():
 p=subprocess.run(['python3',str(T/'vindex.py'),'claim',str(b),str(cp),'achain16'],capture_output=True,text=True)
 rec.update(claim_rc=p.returncode,claim=p.stdout.strip());(R/'achain16-record.json').write_text(json.dumps(rec,indent=2)+'\n')
else:rec=json.loads((R/'achain16-record.json').read_text())
print(comparison,'claim',rec['claim_rc'])
if rec['claim_rc']==0:
 rec.update(status='retained',reused=True);(R/'achain16-record.json').write_text(json.dumps(rec,indent=2)+'\n')
if rec['claim_rc']!=1:sys.exit(0 if rec['claim_rc'] in (0,3) else 2)
phase='achain16-joined';files={}
def add(p,name=None):
 p=Path(p);files[name or str(p.relative_to('/workspaces'))]=(p.read_bytes(),0o755 if p.name=='verify-b' else 0o644)
for n in ('gen.json','artifacts.json','trusted_arm64.bpf.o','trusted_arm64.proof.o'):add(d/n)
for n in row[4:6]:add(n)
inner=R/(key+'.json');inner.write_text(json.dumps(ctx0['inner_shapes'])+'\n');add(inner,'kprog-raw/verify-arm64-20261202/inner/'+key+'.json')
req=R/(phase+'.tsv');req.write_text('\t'.join(row)+'\n');add(req)
add(W/'kprog/verify/verify_guest.py','repository/kprog/verify/verify_guest.py');add(binary)
ident=dict(phase=phase,keys=[key],source_commit=g['source_commit'],verify_commit=rec['verify_commit'],files={n:hashlib.sha256(data).hexdigest() for n,(data,m) in files.items()})
ip=R/(phase+'-identity.json');ip.write_text(json.dumps(ident,indent=2)+'\n');add(ip)
with tarfile.open(R/(phase+'-input.tar.gz'),'w:gz') as t:
 for name,(data,modebits) in files.items():
  m=tarfile.TarInfo(name);m.size=len(data);m.mode=modebits;t.addfile(m,io.BytesIO(data))
(R/'jobs.json').write_text(json.dumps([dict(phase=phase,keys=[key],host=1)])+'\n')
(R/'schedule.done').write_text('complete\n');rec['phase']=phase;(R/'achain16-record.json').write_text(json.dumps(rec,indent=2)+'\n')
print('packaged',phase)
