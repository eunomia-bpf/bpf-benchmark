"""Compare generated request B, reuse indexed verdicts, or load it once."""
import hashlib,json,os,subprocess,sys
from pathlib import Path
raw=Path('/workspaces/kprog-raw/vfhist9');work=Path('/var/tmp/kprog-worktrees/kprog-vfhist9')
tools=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools')
key='x86_kvm_corpus_20261201_143829_608812-post-x5cCW4'
def call(args,**kwargs):
 return subprocess.run([str(x) for x in args],stdin=subprocess.DEVNULL,capture_output=True,text=True,**kwargs)
def save(name,data):
 (raw/name).write_text(json.dumps(data,indent=2)+'\n')
g=raw/'gen'/key
if not (g/'gen.json').exists():
 print('generation pending');sys.exit(3)
gen=json.loads((g/'gen.json').read_text())
if gen['status']!='generated':
 save('candidate-completion.json',dict(status='generation-error',generation=gen));print('generation-error');sys.exit(2)
obj=g/'trusted_x86.bpf.o';comparisons=[]
for name,path in [('prior_4bc7e32712',Path('/workspaces/kprog-raw/vfhist8/gen')/key/'trusted_x86.bpf.o'),('candidate_022f0a75bc',Path('/workspaces/kprog-raw/vfhist4/gen')/key/'trusted_x86.bpf.o')]:
 p=call(['python3',tools/'bsame.py',path,obj]);comparisons.append(dict(name=name,exit=p.returncode,result=p.stdout.strip(),error=p.stderr[-800:]))
save('candidate-comparisons.json',comparisons)
row=(raw/'requests.tsv').read_text().rstrip('\n').split('\t')
art=json.loads((g/'artifacts.json').read_text())
inner=raw/'inner'
sys.path.insert(0,str(tools))
from vindex import request_context
binary=Path('/workspaces/kprog-raw/verify-separate-20261201/bin/verify-b')
context=request_context(row,art,hashlib.sha256(binary.read_bytes()).hexdigest(),json.loads((inner/f'{key}.json').read_text()))
context_path=raw/'candidate-context.json';save('candidate-context.json',context)
if comparisons[0]['result'].split()[0:1]==['same']:
 p=call(['python3',tools/'vindex.py','lookup',obj,context_path]);(raw/'lookup.json').write_text(p.stdout)
 save('candidate-completion.json',dict(status='same-retained',lookup_exit=p.returncode,loads=0,claims=0));print('same-retained');sys.exit(0)
p=call(['python3',tools/'vindex.py','claim',obj,context_path,'vfhist9']);(raw/'candidate-claim.json').write_text(p.stdout or p.stderr)
if p.returncode!=1:
 save('candidate-completion.json',dict(status={0:'retained',3:'busy',2:'index-error'}.get(p.returncode,'claim-error'),claim_exit=p.returncode,loads=0));print('claim exit',p.returncode);sys.exit(0 if p.returncode in [0,3] else 2)
source=call(['git','-C',str(work),'rev-parse','HEAD']).stdout.strip()
save('candidate-load-provenance.json',dict(generation_commit=gen['source_commit'],verify_source_commit=source,verify_b_sha256=context['verify_b_sha256'],verify_guest_sha256=hashlib.sha256((work/'kprog/verify/verify_guest.py').read_bytes()).hexdigest()))
out=raw/'guest-002';env=dict(os.environ,REQ=str(raw/'requests.tsv'),INNER=str(inner),CPUS='8-11',VCPUS='4',MEM='16G')
with (raw/'guest-002.log').open('w') as log:
 p=subprocess.run(['bash',str(work/'kprog/verify/run_guest.sh'),'1',str(raw/'gen'),str(out)],env=env,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
result=out/f'{key}.json';log=out/f'{key}.log.gz'
if not result.exists():
 save('candidate-completion.json',dict(status='guest-error',guest_exit=p.returncode,claim_exit=1,loads=0));print('guest-error');sys.exit(2)
r=json.loads(result.read_text());status=r.get('status')
if status not in ['accepted','refused']:
 save('candidate-completion.json',dict(status=status,guest_exit=p.returncode,claim_exit=1,loads=0));print(status);sys.exit(2)
p=call(['python3',tools/'vindex.py','add',obj,context_path,status,log,'vfhist9']);(raw/'candidate-add.json').write_text(p.stdout or p.stderr)
v=call(['python3',tools/'vlog.py',log]);(raw/'candidate-vlog.txt').write_text(v.stdout)
save('candidate-completion.json',dict(status=status,claim_exit=1,add_exit=p.returncode,loads=1,log=str(log),generation_commit=gen['source_commit'],verify_source_commit=source))
print(json.dumps(dict(status=status,loads=1,add_exit=p.returncode)),flush=True)
