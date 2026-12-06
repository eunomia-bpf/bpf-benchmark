from pathlib import Path
import json,tarfile,hashlib,subprocess
R=Path('/workspaces/kprog-raw/arange135');T=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools');phase=__import__('sys').argv[1];out=R/'results'/phase;out.mkdir(parents=True,exist_ok=True)
with tarfile.open(R/(phase+'-result.tar.gz')) as t:
 for m in t:
  assert m.isfile() and Path(m.name).name==m.name
  (out/m.name).write_bytes(t.extractfile(m).read())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ident=json.loads((out/(phase+'-spark-identity.json')).read_text());local=json.loads((R/(phase+'-identity.json')).read_text());assert ident['input_archive_sha256']==sha(R/(phase+'-input.tar.gz'));assert ident['image_sha256']=='0977c4b227eaacd85b5a1b58f7eb586d2858670210a1485831e374e806887265';assert ident['verified_members']==len(local['files']);assert ident['verify_b_sha256']==sha(Path('/workspaces/kprog-raw/verify-arm64-20261202/bin/verify-b'))
assert ident['verify_guest_sha256']==local['files']['repository/kprog/verify/verify_guest.py']
for name,h in ident['files'].items():assert sha(out/name)==h
rec=json.loads((R/'load-records.json').read_text())
for x in rec:
 if x.get('claim_rc') != 1: continue
 key=x['request'];
 if key not in local['keys']:continue
 v=json.loads((out/(key+'.json')).read_text());assert v['status'] in ['accepted','refused'];log=out/(key+'.log.gz');b=Path('/workspaces/kprog-raw/arange134/gen')/key/'trusted_arm64.bpf.o'
 p=subprocess.run(['python3',str(T/'vindex.py'),'add',str(b),x['context'],v['status'],str(log),'arange135'],capture_output=True,text=True,stdin=subprocess.DEVNULL);assert p.returncode==0,p.stdout+p.stderr;x['verdict']=v['status'];x['log']=str(log);x['index']=json.loads(p.stdout);x['guest_result']=v;print(key.rsplit('-',1)[1],v['status'])
(R/(phase+'-verdicts.json')).write_text(json.dumps(rec,indent=2)+'\n')
logs=[str(out/(key+'.log.gz')) for key in local['keys']]
p=subprocess.run(['python3',str(T/'vlog.py'),*logs],capture_output=True,text=True,stdin=subprocess.DEVNULL);assert p.returncode==0,p.stdout+p.stderr
(R/(phase+'-vlog.txt')).write_text(p.stdout);print(p.stdout.strip())
# The added pair has the same B and actual load inputs. Reuse the first result.
for x in rec:
 if x.get('claim_rc')!=3:continue
 key=x['request'];b=Path('/workspaces/kprog-raw/arange134/gen')/key/'trusted_arm64.bpf.o'
 p=subprocess.run(['python3',str(T/'vindex.py'),'lookup',str(b),x['context']],capture_output=True,text=True,stdin=subprocess.DEVNULL)
 assert p.returncode in (0,1),p.stdout+p.stderr
 if p.returncode==0:
  (R/(key+'-reuse.json')).write_text(p.stdout+'\n');print(key.rsplit('-',1)[1],'retained verdict reused; zero load')
(R/(phase+'-collect.done')).write_text('complete\n')
