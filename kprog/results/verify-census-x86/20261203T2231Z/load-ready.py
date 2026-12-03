from pathlib import Path
import os,json,subprocess,datetime,hashlib,sys
R=Path('/workspaces/kprog-raw/xcensus13');G=Path('/workspaces/kprog-raw/xcensus12');M=Path('/workspaces/repository')
# Resource ownership remains with the running inherited two-worker generator.
pid=int((G/'generation-worker.pid').read_text());stat=Path(f'/proc/{pid}/stat')
if stat.exists() and stat.read_text().split()[2]!='Z':raise SystemExit(f'generation worker {pid} is still active; no load started')
for script in ('index.py','enrich.py','compare.py'):subprocess.run(['python3',str(R/script)],stdin=subprocess.DEVNULL,check=True)
rows={l.split('\t')[2]:l for l in (G/'requests.tsv').read_text().splitlines()};ds=[json.loads(l) for l in (R/'decisions.jsonl').read_text().splitlines()]
# Preserve every prior attempt, including an attempt without a completed loader JSON.
attempts=[]
for key in (G/'load-attempted.txt').read_text().splitlines():
 gj=G/'gen'/key/'trusted_x86.bpf.o'
 if gj.exists() or Path(str(gj)+'.zst').exists():
  p=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py','--digest',str(gj)],stdin=subprocess.DEVNULL,capture_output=True,text=True,check=True);attempts.append(p.stdout.split()[0])
ledger=R/'load-attempts.jsonl'
if ledger.exists():attempts += [json.loads(l)['canonical_sha256'] for l in ledger.read_text().splitlines()]
ready=[d for d in ds if d['mode']=='needs-load' and d['canonical_sha256'] not in attempts]
if not ready:raise SystemExit('no distinct unattempted B needs loading')
stamp=datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ');req=R/f'load-{stamp}.tsv';out=R/f'verdicts-{stamp}';req.write_text(''.join(rows[d['post']]+'\n' for d in ready));out.mkdir()
files=['verify_guest.py','verify_b.cpp','inner_shapes.py','run_guest.sh']
def hashes():return {f:hashlib.sha256((M/'kprog/verify'/f).read_bytes()).hexdigest() for f in files}
utility=subprocess.check_output(['git','-C',str(M),'log','-1','--format=%H','--','kprog/verify'],text=True).strip();before=hashes();record=dict(verify_commit=utility,before=before,posts=[d['post'] for d in ready],request_file=str(req),verdict_dir=str(out))
(R/f'load-tools-{stamp}.json').write_text(json.dumps(record,indent=2))
with ledger.open('a') as f:
 for d in ready:f.write(json.dumps(dict(post=d['post'],key=d['key'],canonical_sha256=d['canonical_sha256'],time=stamp,verdict_dir=str(out),source_commit=d['source_commit'],verify_commit=utility))+'\n')
 f.flush();os.fsync(f.fileno())
env=dict(os.environ,REQ=str(req),INNER='/workspaces/kprog-raw/verify-baseline-20261202/inner',MEM='3G',VCPUS='2',CPUS='8-19')
with (R/f'guest-{stamp}.log').open('w') as f:
 p=subprocess.run(['bash',str(M/'kprog/verify/run_guest.sh'),'2',str(G/'gen'),str(out)],env=env,stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT)
record.update(after=hashes(),guest_rc=p.returncode);(R/f'load-tools-{stamp}.json').write_text(json.dumps(record,indent=2))
logs=sorted(out.glob('*.log.gz'))
if logs:
 with (R/f'vlog-{stamp}.tsv').open('w') as f:subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vlog.py',*map(str,logs)],stdin=subprocess.DEVNULL,stdout=f,check=True)
assert before==record['after'],'verification source changed during the recorded batch'
for script in ('index.py','enrich.py','compare.py','report.py'):subprocess.run(['python3',str(R/script)],stdin=subprocess.DEVNULL,check=True)
print('batch complete',stamp,'requests',len(ready),'loader JSONs',len(list(out.glob('*.json'))),'guest rc',p.returncode)
