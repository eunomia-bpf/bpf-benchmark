from pathlib import Path
import sys,json,subprocess,hashlib,tarfile,io,csv
sys.path.insert(0,'/workspaces/.agent-state/kprog-lanes/coordinator/tools')
from vindex import request_context
R=Path('/workspaces/kprog-raw/copyhelper');W=Path('/var/tmp/kprog-worktrees/kprog-copyhelper');phase=sys.argv[1]
source=R/('pilot.tsv' if phase=='pilot' else 'arm64-requests.tsv')
old={x['post']:x for x in json.loads((R/'before.json').read_text())};control=json.loads((R/'accepted-control-before.json').read_text());control['vlog']=control['log'];old[control['post']]=control;index=list(csv.DictReader(open('/workspaces/kprog-raw/coordinator/vindex.tsv'),delimiter='\t'));records=[];selected=[];files={}
binary=Path('/workspaces/kprog-raw/azcopy4/bin/verify-b');bh=hashlib.sha256(binary.read_bytes()).hexdigest()
def add(p,name=None):
 p=Path(p);name=name or str(p.relative_to('/workspaces'))
 data=p.read_bytes() if p.exists() else subprocess.check_output(['zstd','-dcq',str(p)+'.zst'],stdin=subprocess.DEVNULL)
 files[name]=(data,0o755 if name.endswith('/verify-b') else 0o644)
for line in source.read_text().splitlines():
 row=line.split('\t');key=row[0]+'-'+row[2];d=R/'gen'/key
 if not (d/'gen.json').exists() or json.loads((d/'gen.json').read_text())['status']!='generated':continue
 if (R/'verdicts'/(key+'.json')).exists():continue
 b=d/'trusted_arm64.bpf.o';art=json.loads((d/'artifacts.json').read_text());o=old.get(row[2]);record=dict(post=row[2],B=str(b))
 if o:
  comparison=subprocess.check_output(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py',o['retained_B'],str(b)],stdin=subprocess.DEVNULL,text=True).strip();record['comparison']=comparison
  previous=sorted([x for x in index if x['request']==key],key=lambda x:x['time'],reverse=True)
  if previous:
   recent=previous[0]['object'];record['recent_retained_B']=recent;record['recent_comparison']=subprocess.check_output(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py',recent,str(b)],stdin=subprocess.DEVNULL,text=True).strip()
  if comparison.startswith('same '):record.update(status=o['status'],mode='same-retained-B',log=o['vlog']);records.append(record);continue
 inner=Path('/workspaces/kprog-raw/verify-arm64-20261202/inner')/(key+'.json')
 shapes=json.loads(inner.read_text()) if inner.exists() else {}
 globals_=None
 if o:
  p=Path(o['vlog'].removesuffix('.log.gz')+'.json')
  if p.exists():globals_=json.loads(p.read_text()).get('resolved_globals')
 context=request_context(row,art,bh,shapes,globals_)
 cp=R/'contexts'/(key+'.json');cp.parent.mkdir(exist_ok=True);cp.write_text(json.dumps(context,indent=2)+'\n')
 p=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py','lookup',str(b),str(cp)],stdin=subprocess.DEVNULL,capture_output=True,text=True)
 record.update(context=str(cp),index_rc=p.returncode,index=p.stdout.strip(),index_error=p.stderr.strip())
 if p.returncode==0:record.update(status=json.loads(p.stdout)['verdict'],mode='shared-verdict-index');records.append(record);continue
 if p.returncode!=1:raise RuntimeError(p.stderr+p.stdout)
 record['mode']='first-changed-B-load';records.append(record);selected.append(line)
 for name in ('gen.json','artifacts.json','trusted_arm64.bpf.o','trusted_arm64.proof.o'):add(d/name)
 for name in row[4:6]:add(name)
 if inner.exists():add(inner)
req=R/(phase+'-load.tsv');req.write_text(''.join(x+'\n' for x in selected));add(req)
add(W/'kprog/verify/verify_guest.py','repository/kprog/verify/verify_guest.py');add(binary,'kprog-raw/copyhelper/bin/verify-b')
with tarfile.open(R/(phase+'-input.tar.gz'),'w:gz') as t:
 for name,(data,mode) in files.items():
  m=tarfile.TarInfo(name);m.size=len(data);m.mode=mode;t.addfile(m,io.BytesIO(data))
identity=dict(phase=phase,records=records,verify_commit=subprocess.check_output(['git','-C',str(W),'log','-1','--format=%H','--','kprog/verify'],text=True).strip(),verify_b_sha256=bh,source_commit=(R/'production-commit.txt').read_text().strip(),shaping_sha256=hashlib.sha256((W/'kprog/verifier_shaping.py').read_bytes()).hexdigest(),files={name:hashlib.sha256(data).hexdigest() for name,(data,_) in files.items()})
(R/(phase+'-identity.json')).write_text(json.dumps(identity,indent=2)+'\n')
print('packaged',phase,len(selected),(R/(phase+'-input.tar.gz')).stat().st_size,'bytes')
