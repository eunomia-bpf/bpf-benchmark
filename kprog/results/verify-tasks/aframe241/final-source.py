import hashlib,json,resource,subprocess,time
from pathlib import Path
R=Path('/workspaces/kprog-raw/aframe241');T=Path('/var/tmp/kprog-tmp/aframe241')
resource.setrlimit(resource.RLIMIT_AS,(6291456*1024,6291456*1024))
expected={x['path']:x['sha256'] for x in json.loads((R/'artifact-identities.json').read_text())}[str(T/'compact.bc')]
rows=[]
for name,cmd in [('reshape',[str(T/'optimizer-region'),'/var/tmp/kprog-tmp/aframe234/compact.bc',str(T/'snapshots.bc'),'--reshape','131072']),('promote',['opt-18','-passes=function(sroa,simplifycfg),globaldce',str(T/'snapshots.bc'),'-o',str(T/'compact.bc')]),('verify',['opt-18','-passes=verify',str(T/'compact.bc'),'-disable-output'])]:
 start=time.monotonic()
 with (R/('final-source-'+name+'.log')).open('w') as out:
  p=subprocess.run(cmd,stdin=subprocess.DEVNULL,stdout=out,stderr=out)
 rows.append(dict(stage=name,returncode=p.returncode,seconds=time.monotonic()-start,command=cmd))
 if p.returncode:raise SystemExit(p.returncode)
actual=hashlib.sha256((T/'compact.bc').read_bytes()).hexdigest()
(R/'final-source.json').write_text(json.dumps(dict(commit='1b3c64aa7f',expected_measured_sha256=expected,final_source_sha256=actual,same_typed_input=actual==expected,stages=rows),indent=2)+'\n')
