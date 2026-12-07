from pathlib import Path
import sys,subprocess,json,hashlib,tarfile,io
R=Path('/workspaces/kprog-raw/aframe303');W=Path('/var/tmp/kprog-worktrees/kprog-aframe302');T=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools');sys.path.insert(0,str(T))
from vindex import request_context
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
row=R.joinpath('requests.tsv').read_text().strip('\n').split('\t');key=row[0]+'-'+row[2];d=Path('/workspaces/kprog-raw/aframe302/generated')/key
G=json.loads((d/'gen.json').read_text());assert G['status']=='generated',G.get('error_head');assert G['source_commit']==G['source_commit_end'];assert not G['source_diff'] and not G['source_diff_end'];assert G['source_content']==G['source_content_end']
assert json.loads(Path('/workspaces/kprog-raw/aframe302/generated-checks.json').read_text())['rounded_chain'] <= 512
old=json.loads((R/'prior-index-record.json').read_text());B=d/'trusted_arm64.bpf.o'
p=subprocess.run(['python3',str(T/'bsame.py'),old['object'],str(B)],capture_output=True,text=True,stdin=subprocess.DEVNULL,check=True);comparison=p.stdout.strip();(R/'comparison.txt').write_text(comparison+'\n')
print('comparison',comparison,flush=True)
if comparison.startswith('same '):
 (R/'reuse.json').write_text(json.dumps(old,indent=2)+'\n');sys.exit(0)
ctx0=json.loads(old['context']);art=json.loads((d/'artifacts.json').read_text());binary=Path('/workspaces/kprog-raw/verify-arm64-20261202/bin/verify-b');ctx=request_context(row,art,sha(binary),ctx0['inner_shapes'],ctx0['globals']);cp=R/'context.json';cp.write_text(json.dumps(ctx,indent=2)+'\n')
p=subprocess.run(['python3',str(T/'vindex.py'),'claim',str(B),str(cp),'aframe303'],capture_output=True,text=True,stdin=subprocess.DEVNULL);(R/'claim.json').write_text(json.dumps(dict(rc=p.returncode,stdout=p.stdout,stderr=p.stderr),indent=2)+'\n');print('claim',p.returncode,p.stdout.strip(),flush=True)
if p.returncode in (0,3):sys.exit(0)
assert p.returncode==1,p.stdout+p.stderr
phase='aframe303-000';files={}
def add(p,name=None):
 p=Path(p);files[name or str(p.relative_to('/workspaces'))]=(p.read_bytes(),0o755 if p.name=='verify-b' else 0o644)
for n in ['gen.json','artifacts.json','trusted_arm64.bpf.o','trusted_arm64.proof.o']:add(d/n,'kprog-raw/aframe303/generated/'+key+'/'+n)
for n in row[4:6]:add(n)
inner=R/'inner.json';inner.write_text(json.dumps(ctx0['inner_shapes'])+'\n');add(inner,'kprog-raw/verify-arm64-20261202/inner/'+key+'.json')
req=R/(phase+'.tsv');req.write_text('\t'.join(row)+'\n');add(req)
add(W/'kprog/verify/verify_guest.py','repository/kprog/verify/verify_guest.py');add(binary)
ident=dict(phase=phase,keys=[key],source_commit=G['source_commit'],verify_commit=G['source_commit'],verify_guest_sha256=sha(W/'kprog/verify/verify_guest.py'),files={n:hashlib.sha256(data).hexdigest() for n,(data,m) in files.items()})
ip=R/(phase+'-identity.json');ip.write_text(json.dumps(ident,indent=2)+'\n');add(ip)
with tarfile.open(R/(phase+'-input.tar.gz'),'w:gz') as t:
 for name,(data,mode) in files.items():
  m=tarfile.TarInfo(name);m.size=len(data);m.mode=mode;t.addfile(m,io.BytesIO(data))
(R/'jobs.json').write_text(json.dumps([dict(phase=phase,keys=[key],host=1)],indent=2)+'\n');(R/'schedule.done').write_text('complete\n');print('packaged',key,'source',G['source_commit'],flush=True)
