"""Associate exact native-input and request-context twins with their retained B."""
import hashlib,json,subprocess,sys
from pathlib import Path
raw=Path('/workspaces/kprog-raw/cxa-counted4')
prior=Path('/workspaces/kprog-raw/cxa-countloops')
sys.path.insert(0,'/workspaces/.agent-state/kprog-lanes/coordinator/tools')
from vindex import request_context,load_inputs
vindex='/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py'
landed=sys.argv[1]
repo='/workspaces/repository'
subprocess.run(['git','-C',repo,'merge-base','--is-ancestor',landed,'master'],check=True)
subprocess.run(['git','-C',repo,'diff','--exit-code','f79ed8cff9',landed,'--','kprog/arm64','kprog/verifier_shaping.py'],check=True)
rows=[r.split('\t') for r in (prior/'requests.tsv').read_text().splitlines()]
records=[]
for post,twins in json.loads((prior/'twins.json').read_text()).items():
 rep=next(r for r in rows if r[2]==post);key=rep[0]+'-'+post
 cf=raw/(key+'.two-latch3.context.json')
 if not cf.exists():continue
 context=json.loads(cf.read_text());art=json.loads((raw/'gen-two-latch3'/key/'artifacts.json').read_text())
 obj=raw/'gen-two-latch3'/key/'trusted_arm64.bpf.o'
 p=subprocess.run(['python3',vindex,'lookup',str(obj),str(cf)],capture_output=True,text=True)
 if p.returncode!=0:
  records.append(dict(request=key,status='lookup',exit=p.returncode));continue
 retained=json.loads(p.stdout)
 if retained['verdict']!='accepted':
  records.append(dict(request=key,status=retained['verdict']));continue
 native=Path(rep[4]).read_bytes()
 for twin in twins:
  twin_key=twin[0]+'-'+twin[2]
  if Path(twin[4]).read_bytes()!=native or twin[3]!=rep[3]:
   records.append(dict(request=twin_key,status='different native input'));continue
  ctx=request_context(twin,art,context['verify_b_sha256'],context['inner_shapes'])
  if load_inputs(ctx)!=load_inputs(context):
   records.append(dict(request=twin_key,status='different context'));continue
  out=raw/(twin_key+'.two-latch3.context.json');out.write_text(json.dumps(ctx,indent=2))
  p=subprocess.run(['python3',vindex,'add',str(obj),str(out),'accepted',retained['log'],'cxa-counted4'],capture_output=True,text=True)
  records.append(dict(request=twin_key,status='accepted' if p.returncode==0 else 'index error',
                      native_sha256=hashlib.sha256(native).hexdigest(),representative=key,
                      source_commit=json.loads((raw/'gen-two-latch3'/key/'gen.json').read_text())['source_commit'],
                      log=retained['log'],index_output=p.stdout+p.stderr))
(Path('/workspaces/kprog-raw/cxa-counted4')/'harvest3.json').write_text(json.dumps(records,indent=2))
print('accepted twin associations',sum(r['status']=='accepted' for r in records),flush=True)
