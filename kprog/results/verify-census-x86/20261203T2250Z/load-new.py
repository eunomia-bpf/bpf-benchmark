from pathlib import Path
import json,subprocess,datetime,os,hashlib,sys
sys.path.insert(0,'/workspaces/kprog-raw/xcensus14')
from vindex_gate import gate, record, reuse
R=Path('/workspaces/kprog-raw/xcensus14');M=Path('/workspaces/repository')
pf=R/'generation-worker.pid'
if pf.exists():
 pid=int(pf.read_text());st=Path(f'/proc/{pid}/stat')
 if st.exists() and st.read_text().split()[2]!='Z':raise SystemExit('generation active; loads wait for its resource share')
subprocess.run(['python3',str(R/'refresh-index.py')],stdin=subprocess.DEVNULL,check=True)
ds=[json.loads(l) for l in (R/'refresh-decisions.jsonl').read_text().splitlines()];attempted={(d['post'],d['canonical_sha256']) for d in map(json.loads,(R/'load-attempts.jsonl').read_text().splitlines())}
cache=json.loads((R/'digest-cache.json').read_text());old=Path('/workspaces/kprog-raw/xcensus12')
for key in (old/'load-attempted.txt').read_text().splitlines():
 obj=str(old/'gen'/key/'trusted_x86.bpf.o');dg=cache.get(obj)
 if not dg and (Path(obj).exists() or Path(obj+'.zst').exists()):dg=subprocess.check_output(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py','--digest',obj],stdin=subprocess.DEVNULL,text=True).split()[0]
 if dg:attempted.add(('post-'+key.split('-post-')[-1],dg))
ready=[d for d in ds if d['mode']=='needs-load' and (d['post'],d['canonical_sha256']) not in attempted]
blocked=[d for d in ds if d['mode']=='needs-load' and (d['post'],d['canonical_sha256']) in attempted]
(R/'attempt-blocks.jsonl').write_text(''.join(json.dumps(d)+chr(10) for d in blocked))
reqs={l.split('\t')[2]:l for p in (Path('/workspaces/kprog-raw/xcensus12/requests.tsv'),R/'requests.tsv') for l in p.read_text().splitlines()}
for gen in sorted({str(Path(d['current_gen_json']).parent.parent) for d in ready}):
 candidates=[d for d in ready if str(Path(d['current_gen_json']).parent.parent)==gen]
 xs,deferred=gate(candidates,reqs)
 if not xs:continue
 stamp=datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ');req=R/f'load-{stamp}.tsv';out=R/f'verdicts-{stamp}';req.write_text(''.join(reqs[d['post']]+'\n' for d in xs));out.mkdir()
 files=['verify_guest.py','verify_b.cpp','inner_shapes.py','run_guest.sh']
 def hashes():return dict({f:hashlib.sha256((M/'kprog/verify'/f).read_bytes()).hexdigest() for f in files},verify_b_binary=hashlib.sha256(Path('/workspaces/kprog-raw/verify-separate-20261201/bin/verify-b').read_bytes()).hexdigest(),kernel_image=hashlib.sha256(Path('/workspaces/.agent-state/kprog-ck/build-x86/arch/x86/boot/bzImage').read_bytes()).hexdigest())
 utility=subprocess.check_output(['git','-C',str(M),'log','-1','--format=%H','--','kprog/verify'],text=True).strip();before=hashes();rec=dict(verify_commit=utility,before=before,posts=[d['post'] for d in xs],request_file=str(req),verdict_dir=str(out),generation_dir=gen)
 (R/f'load-tools-{stamp}.json').write_text(json.dumps(rec,indent=2))
 with (R/'load-attempts.jsonl').open('a') as f:
  for d in xs:f.write(json.dumps(dict(post=d['post'],key=d['key'],canonical_sha256=d['canonical_sha256'],time=stamp,verdict_dir=str(out),generation_dir=gen,source_commit=d['source_commit'],verify_commit=utility))+'\n')
  f.flush();os.fsync(f.fileno())
 env=dict(os.environ,REQ=str(req),INNER='/workspaces/kprog-raw/verify-baseline-20261202/inner',MEM='3G',VCPUS='2',CPUS='8-19')
 with (R/f'guest-{stamp}.log').open('w') as f:p=subprocess.run(['bash',str(M/'kprog/verify/run_guest.sh'),'2',gen,str(out)],env=env,stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT)
 rec.update(after=hashes(),guest_rc=p.returncode);(R/f'load-tools-{stamp}.json').write_text(json.dumps(rec,indent=2));assert before==rec['after'],'load source changed during batch'
 logs=sorted(out.glob('*.log.gz'))
 if logs:
  with (R/f'vlog-{stamp}.tsv').open('w') as f:subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vlog.py',*map(str,logs)],stdin=subprocess.DEVNULL,stdout=f,check=True)
 record(xs,out,utility,reqs)
 reuse(deferred,reqs)
 print('loaded batch',stamp,len(xs),'records',len(list(out.glob('*.json'))),'guest rc',p.returncode,flush=True)
subprocess.run(['python3',str(R/'refresh-index.py')],stdin=subprocess.DEVNULL,check=True)
