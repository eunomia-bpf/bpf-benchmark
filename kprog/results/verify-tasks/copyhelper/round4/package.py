from pathlib import Path
import sys,json,csv,subprocess,hashlib,tarfile,io
sys.path.insert(0,'/workspaces/.agent-state/kprog-lanes/coordinator/tools')
from vindex import request_context
R=Path('/workspaces/kprog-raw/copyhelper/round4');W=Path('/var/tmp/kprog-worktrees/kprog-copyhelper');phase=sys.argv[1]
records=[];selected=[];files={};pending={}
seen={r['post'] for f in R.glob('*-identity.json') for r in json.loads(f.read_text())['records']}
index=list(csv.DictReader(open('/workspaces/kprog-raw/coordinator/vindex.tsv'),delimiter='\t'))
binary=Path('/workspaces/kprog-raw/azcopy4/bin/verify-b');bh=hashlib.sha256(binary.read_bytes()).hexdigest()
def add(p,name=None):
 p=Path(p);name=name or str(p.relative_to('/workspaces'))
 data=p.read_bytes() if p.exists() else subprocess.check_output(['zstd','-dcq',str(p)+'.zst'],stdin=subprocess.DEVNULL)
 files[name]=(data,0o755 if name.endswith('/verify-b') else 0o644)
for line in (R/'all-requests.tsv').read_text().splitlines():
 row=line.split('\t');key=row[0]+'-'+row[2];d=R/'gen'/key
 if (phase!='final' and row[2] in seen) or not (d/'gen.json').exists():continue
 g=json.loads((d/'gen.json').read_text())
 if g['status']!='generated':continue
 b=d/'trusted_arm64.bpf.o';art=json.loads((d/'artifacts.json').read_text())
 prior=sorted([v for v in index if v['request']==key],key=lambda v:v['time'],reverse=True)
 if not prior:raise RuntimeError('no retained identity for '+key)
 previous=prior[0]['object']
 comparison=subprocess.check_output(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py',previous,str(b)],text=True,stdin=subprocess.DEVNULL).strip()
 record=dict(post=row[2],app=row[1],B=str(b),recent_retained_B=previous,before=prior[0]['verdict'],before_log=prior[0]['log'],comparison=comparison)
 inner=Path('/workspaces/kprog-raw/verify-arm64-20261202/inner')/(key+'.json')
 cp=R/'contexts'/(key+'.json');cp.parent.mkdir(exist_ok=True)
 prior_context=json.loads(prior[0]['context']);globals_=prior_context['globals']
 context=request_context(row,art,bh,json.loads(inner.read_text()) if inner.exists() else {},globals_)
 cp.write_text(json.dumps(context,indent=2)+'\n')
 p=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py','lookup',str(b),str(cp)],stdin=subprocess.DEVNULL,capture_output=True,text=True)
 record.update(context=str(cp),index_rc=p.returncode,index=p.stdout.strip(),index_error=p.stderr.strip())
 if p.returncode==0:
  v=json.loads(p.stdout);record.update(status=v['verdict'],mode='shared-verdict-index',log=v['log'])
 elif p.returncode==1:
  key_digest=json.loads(p.stdout)['key'];record['load_key']=key_digest
  if key_digest in pending:
   record.update(mode='same-batch-alias',alias_request=pending[key_digest]);records.append(record);continue
  pending[key_digest]=row[2]
  if comparison=='same' and prior_context==context:raise RuntimeError('same B/context should index '+key)
  record.update(mode='first-changed-B-load');selected.append(line)
  for name in ('gen.json','artifacts.json','trusted_arm64.bpf.o','trusted_arm64.proof.o'):add(d/name)
  for name in row[4:6]:add(name)
  if inner.exists():add(inner)
 else:raise RuntimeError(p.stdout+p.stderr)
 records.append(record)
req=R/(phase+'-load.tsv');req.write_text(''.join(l+'\n' for l in selected));add(req)
add(W/'kprog/verify/verify_guest.py','repository/kprog/verify/verify_guest.py');add(binary,'kprog-raw/copyhelper/round4/bin/verify-b')
with tarfile.open(R/(phase+'-input.tar.gz'),'w:gz') as t:
 for name,(data,mode) in files.items():
  m=tarfile.TarInfo(name);m.size=len(data);m.mode=mode;t.addfile(m,io.BytesIO(data))
identity=dict(phase=phase,records=records,verify_commit=subprocess.check_output(['git','-C',str(W),'log','-1','--format=%H','--','kprog/verify'],text=True).strip(),verify_b_sha256=bh,source_commit=(R/'source-commit.txt').read_text().strip(),files={n:hashlib.sha256(d).hexdigest() for n,(d,_) in files.items()})
(R/(phase+'-identity.json')).write_text(json.dumps(identity,indent=2)+'\n');print('packaged',phase,'records',len(records),'loads',len(selected),'bytes',(R/(phase+'-input.tar.gz')).stat().st_size)
