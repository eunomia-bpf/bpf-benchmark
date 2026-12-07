from pathlib import Path
import json,tarfile,hashlib,subprocess
R=Path('/workspaces/kprog-raw/atetframe319');phase='atetframe319-001';a=R/(phase+'-result.tar.gz');assert a.exists(),'result archive not yet present'
out=R/'results'/phase;out.mkdir(parents=True,exist_ok=True)
with tarfile.open(a) as t:
 for m in t:
  assert m.isfile() and not m.name.startswith('/') and '..' not in Path(m.name).parts
  (out/m.name).write_bytes(t.extractfile(m).read())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ident=json.loads((out/(phase+'-spark-identity.json')).read_text());local=json.loads((R/(phase+'-identity.json')).read_text());assert ident['input_archive_sha256']==sha(R/(phase+'-input.tar.gz'));assert ident['image_sha256']=='0977c4b227eaacd85b5a1b58f7eb586d2858670210a1485831e374e806887265';assert ident['verified_members']==len(local['files']);assert ident['verify_b_sha256']==local['files']['kprog-raw/verify-arm64-20261202/bin/verify-b']
for n,h in ident['files'].items():assert sha(out/n)==h
records=[]
for key in ident['keys']:
 p=out/(key+'.json');v=json.loads(p.read_text());assert v['status'] in ('accepted','refused'),v
 req=key.rsplit('post-',1)[1];b=Path('/workspaces/kprog-raw/atetframe319/gen')/key/'trusted_arm64.bpf.o';ctx=R/'JJoagQ.context.json';log=p.with_suffix('.log.gz')
 cmd=['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py','add',str(b),str(ctx),v['status'],str(log),'atetframe319'];r=subprocess.run(cmd,capture_output=True,text=True,stdin=subprocess.DEVNULL);assert r.returncode==0,r.stdout+r.stderr
 v.update(B=str(b),context=str(ctx),log=str(log),source_commit=local['source_commit'],verify_commit=local['verify_commit'],index=json.loads(r.stdout));records.append(v)
(R/'load-results.json').write_text(json.dumps(records,indent=2)+'\n')
cmd=['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vlog.py']+[x['log'] for x in records];s=subprocess.check_output(cmd,stdin=subprocess.DEVNULL).decode();(R/'vlog.txt').write_text(s);print('Collected and indexed',len(records),'verdicts')

for script in ('map-source.py', 'analyze-log.py'):
 r=subprocess.run(['python3',str(R/script)],stdin=subprocess.DEVNULL,capture_output=True,text=True)
 (R/(script+'.log')).write_text(r.stdout+r.stderr)
 if r.returncode:raise RuntimeError(script+' exit '+str(r.returncode)+'; indexed verdict remains recorded')
