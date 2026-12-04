from pathlib import Path
import sys,subprocess,json,hashlib,tarfile,io
R=Path('/workspaces/kprog-raw/copyhelper/round6');W=Path('/var/tmp/kprog-worktrees/kprog-copyhelper6');T=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools')
records=json.loads((R/'comparisons.json').read_text());phase=sys.argv[1];files={};selected=[];claimed=[];busy=[]
def add(p,name=None):
 p=Path(p);name=name or str(p.relative_to('/workspaces'));files[name]=(p.read_bytes(),0o755 if p.name=='verify-b' else 0o644)
for x in records:
 if x['arch']!='arm64' or x['status']!='pending-first-load':continue
 p=subprocess.run(['python3',str(T/'vindex.py'),'claim',x['B'],x['context'],'copyhelper6'],capture_output=True,text=True,stdin=subprocess.DEVNULL)
 x.update(claim_rc=p.returncode,claim=p.stdout.strip())
 if p.returncode==0:
  v=json.loads(p.stdout);x.update(status=v['verdict'],log=v['log'],mode='retained-at-claim');continue
 if p.returncode==3:busy.append(x);continue
 if p.returncode!=1:raise RuntimeError(p.stdout+p.stderr)
 selected.append(x['request_line']);claimed.append(x['post']);x['status']='claimed-for-first-load'
 d=Path(x['B']).parent;row=x['request_line'].split('\t')
 for name in ('gen.json','artifacts.json','trusted_arm64.bpf.o','trusted_arm64.proof.o'):add(d/name)
 for name in row[4:6]:add(name)
 add(R/'inner-arm64'/(x['request']+'.json'))
(R/'comparisons.json').write_text(json.dumps(records,indent=2)+'\n')
req=R/(phase+'-load.tsv');req.write_text(''.join(l+'\n' for l in selected));add(req)
add(W/'kprog/verify/verify_guest.py','repository/kprog/verify/verify_guest.py');add('/workspaces/kprog-raw/azcopy4/bin/verify-b','kprog-raw/copyhelper/round6/bin/verify-b')
with tarfile.open(R/(phase+'-input.tar.gz'),'w:gz') as t:
 for name,(data,mode) in files.items():
  m=tarfile.TarInfo(name);m.size=len(data);m.mode=mode;t.addfile(m,io.BytesIO(data))
identity=dict(phase=phase,claimed=claimed,busy=[x['post'] for x in busy],source_commit=(R/'source-commit.txt').read_text().strip(),verify_commit=subprocess.check_output(['git','-C',str(W),'log','-1','--format=%H','--','kprog/verify'],text=True).strip(),files={n:hashlib.sha256(d).hexdigest() for n,(d,_) in files.items()})
(R/(phase+'-identity.json')).write_text(json.dumps(identity,indent=2)+'\n');print('claimed',len(claimed),'busy',len(busy),'archive', (R/(phase+'-input.tar.gz')).stat().st_size)
