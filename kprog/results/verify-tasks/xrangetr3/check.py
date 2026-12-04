from pathlib import Path
import json,subprocess,sys,os,hashlib,time
sys.path.insert(0,'/workspaces/.agent-state/kprog-lanes/coordinator/tools')
from vindex import request_context
R=Path('/workspaces/kprog-raw/xrangetr3');W=Path('/var/tmp/kprog-worktrees/kprog-xrangetr3');T=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools');phase=sys.argv[1];G=R/phase;D=R/(phase+'-checked-decisions');D.mkdir(exist_ok=True);C=R/(phase+'-contexts');C.mkdir(exist_ok=True)
requests=Path(sys.argv[2]) if len(sys.argv)>2 else R/'requests.tsv'
rows=[l.split('\t') for l in requests.read_text().splitlines()];old={r['post']:r for r in json.loads((R/'baseline.json').read_text())};selected=[]
identity=dict(commit=subprocess.check_output(['git','-C',str(W),'rev-parse','HEAD'],text=True).strip(),files={n:hashlib.sha256((W/'kprog/verify'/n).read_bytes()).hexdigest() for n in ('verify_guest.py','verify_b.cpp','inner_shapes.py','run_guest.sh')},verify_b_sha256=hashlib.sha256(Path('/workspaces/kprog-raw/verify-separate-20261201/bin/verify-b').read_bytes()).hexdigest(),kernel_sha256=hashlib.sha256(Path('/workspaces/.agent-state/kprog-ck/build-x86/arch/x86/boot/bzImage').read_bytes()).hexdigest())
(R/(phase+'-verification-identity.json')).write_text(json.dumps(identity,indent=2))
for n,h in identity['files'].items():assert hashlib.sha256((Path('/workspaces/repository/kprog/verify')/n).read_bytes()).hexdigest()==h
subprocess.run(['python3',str(W/'kprog/verify/inner_shapes.py'),str(requests),str(R/'inner')],stdin=subprocess.DEVNULL,check=True)
def call(op,d,*args):
 p=subprocess.run(['python3',str(T/'vindex.py'),op,d['object'],d['context'],*args],stdin=subprocess.DEVNULL,capture_output=True,text=True)
 with (R/(phase+'-vindex.jsonl')).open('a') as f:f.write(json.dumps(dict(post=d['post'],op=op,rc=p.returncode,stdout=p.stdout,stderr=p.stderr))+'\n')
 assert p.returncode in (0,1,3),(p.stdout,p.stderr)
 return p.returncode,json.loads(p.stdout)
for row in rows:
 key=row[0]+'-'+row[2];g=G/key;dest=D/(key+'.json')
 if dest.exists():continue
 gen=json.loads((g/'gen.json').read_text());assert gen['status']=='generated'
 art=json.loads((g/'artifacts.json').read_text());ctx=json.loads(Path(old[row[2]]['context']).read_text());cp=C/(key+'.json')
 shapes=R/'inner'/(key+'.json');ctx=request_context(row,art,identity['verify_b_sha256'],json.loads(shapes.read_text()) if shapes.exists() else {},ctx['globals'])
 cp.write_text(json.dumps(ctx,indent=2));d=dict(key=key,post=row[2],app=row[1],object=str(g/'trusted_x86.bpf.o'),context=str(cp),source_commit=gen['source_commit'],status='pending-load')
 prev=old[row[2]]['B'] if phase=='baseline' or not (R/'current'/key/'trusted_x86.bpf.o').is_file() else str(R/'current'/key/'trusted_x86.bpf.o')
 p=subprocess.run(['python3',str(T/'bsame.py'),prev,d['object']],stdin=subprocess.DEVNULL,capture_output=True,text=True);assert p.returncode in (0,1)
 assert p.stdout.startswith(('same ', 'different:')),p.stdout
 d.update(previous=prev,comparison=p.stdout.strip(),compare_rc=p.returncode)
 if p.stdout.startswith('same '):
  base=old[row[2]] if phase=='baseline' or not (R/'current-checked-decisions'/(key+'.json')).exists() else json.loads((R/'current-checked-decisions'/(key+'.json')).read_text())
  d.update(status=base['status'],mode='same',verifier_log=base['verifier_log'])
 else:
  rc,hit=call('claim',d,'xrangetr3')
  if rc==0:d.update(status=hit['verdict'],mode='retained-index',verifier_log=hit['log'])
  elif rc==1:selected.append((row,d));d['claim']=hit
  else:d.update(status='deferred',claim=hit)
 dest.write_text(json.dumps(d,indent=2));print(row[2],d['comparison'],d['status'],flush=True)
if selected:
 req=R/(phase+'-load.tsv');out=R/(phase+'-verdicts');out.mkdir(exist_ok=True);req.write_text(''.join('\t'.join(row)+'\n' for row,d in selected))
 env=dict(os.environ,REQ=str(req),INNER=str(R/'inner'),MEM='4G',VCPUS='3',CPUS='8-19')
 with (R/(phase+'-guest.log')).open('w') as f:
  p=subprocess.run(['bash',str(W/'kprog/verify/run_guest.sh'),'3',str(G),str(out)],env=env,stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT)
 for row,d in selected:
  v=json.loads((out/(d['key']+'.json')).read_text());assert v['status'] in ('accepted','refused'),v
  ctx=json.loads(Path(d['context']).read_text())
  for n,val in v.get('resolved_globals',{}).items():assert ctx['globals'][n]==val
  log=str(out/(d['key']+'.log.gz'));rc,hit=call('add',d,v['status'],log,'xrangetr3');assert rc==0
  d.update(status=v['status'],mode='first-load',verifier_log=log,verify_commit=identity['commit']);(D/(d['key']+'.json')).write_text(json.dumps(d,indent=2))
  subprocess.run(['python3',str(T/'vlog.py'),log],stdin=subprocess.DEVNULL,check=True)
print('complete',phase,flush=True)
