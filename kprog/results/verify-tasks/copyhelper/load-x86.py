from pathlib import Path
import json,sys,subprocess,hashlib,os,csv,time
R=Path('/workspaces/kprog-raw/copyhelper');W=Path('/var/tmp/kprog-worktrees/kprog-copyhelper');S=Path('/workspaces/repository')
sys.path.insert(0,'/workspaces/.agent-state/kprog-lanes/coordinator/tools');from vindex import request_context
pid=int((R/'paused-x86-driver.pid').read_text())
while True:
 active=[]
 for q in Path('/proc').iterdir():
  if not q.name.isdigit():continue
  try:t=(q/'stat').read_text().split()
  except FileNotFoundError:continue
  if int(t[3])==pid and t[2]!='Z':active.append(q.name)
 if not active:break
 time.sleep(3)
req=R/'x86-requests.tsv';inner=R/'inner-x86';out=R/'verdicts-x86';out.mkdir(exist_ok=True)
subprocess.run(['python3',str(W/'kprog/verify/inner_shapes.py'),str(req),str(inner)],stdin=subprocess.DEVNULL,check=True)
old={r['post']:r for r in json.loads((R/'before.json').read_text())};index=list(csv.DictReader(open('/workspaces/kprog-raw/coordinator/vindex.tsv'),delimiter='\t'))
bin=Path('/workspaces/kprog-raw/verify-separate-20261201/bin/verify-b');bh=hashlib.sha256(bin.read_bytes()).hexdigest();selected=[];records=[]
for line in req.read_text().splitlines():
 row=line.split('\t');key=row[0]+'-'+row[2];d=R/'gen-x86'/key;g=d/'gen.json'
 if not g.exists() or json.loads(g.read_text())['status']!='generated':continue
 b=d/'trusted_x86.bpf.o';o=old[row[2]];record=dict(post=row[2],B=str(b),comparison=[])
 oldobjs=[str(Path(o['loaded_gen_json']).parent/'trusted_x86.bpf.o')]
 prior=sorted([x for x in index if x['request']==key],key=lambda x:x['time'],reverse=True)
 if prior:oldobjs.insert(0,prior[0]['object'])
 for obj in dict.fromkeys(oldobjs):
  comp=subprocess.check_output(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py',obj,str(b)],stdin=subprocess.DEVNULL,text=True).strip();record['comparison'].append(dict(old=obj,result=comp))
 shape=inner/(key+'.json');shapes=json.loads(shape.read_text()) if shape.exists() else {}
 lp=Path(o['verifier_log'].removesuffix('.log.gz')+'.json');resolved=json.loads(lp.read_text()).get('resolved_globals') if lp.exists() else None
 ctx=request_context(row,json.loads((d/'artifacts.json').read_text()),bh,shapes,resolved)
 cp=R/'contexts'/(key+'.json');cp.parent.mkdir(exist_ok=True);cp.write_text(json.dumps(ctx,indent=2)+'\n');record['context']=str(cp)
 p=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py','lookup',str(b),str(cp)],stdin=subprocess.DEVNULL,capture_output=True,text=True);record['index_rc']=p.returncode;record['index']=p.stdout.strip()
 if p.returncode==0:record.update(mode='shared-verdict-index',status=json.loads(p.stdout)['verdict'])
 elif p.returncode==1:record['mode']='first-changed-B-load';selected.append(line)
 else:raise RuntimeError(p.stderr+p.stdout)
 records.append(record)
loadreq=R/'x86-first-load.tsv';loadreq.write_text(''.join(x+'\n' for x in selected))
ident=dict(records=records,verify_commit=subprocess.check_output(['git','-C',str(S),'log','-1','--format=%H','--','kprog/verify'],text=True).strip(),verify_b_sha256=bh,verify_guest_sha256=hashlib.sha256((S/'kprog/verify/verify_guest.py').read_bytes()).hexdigest(),source_commit=(R/'production-commit.txt').read_text().strip())
(R/'x86-identity.json').write_text(json.dumps(ident,indent=2)+'\n');print('x86 first loads',len(selected),flush=True)
if selected:
 env=dict(os.environ,REQ=str(loadreq),INNER=str(inner),MEM='3G',VCPUS='2',CPUS='8-19')
 with (R/'x86-guest.log').open('w') as f:
  p=subprocess.run(['bash',str(W/'kprog/verify/run_guest.sh'),'1',str(R/'gen-x86'),str(out)],env=env,stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT)
 print('x86 guest rc',p.returncode,flush=True)
for x in records:
 key=Path(x['B']).parent.name;p=out/(key+'.json')
 if not p.exists():continue
 rec=json.loads(p.read_text());x.update(status=rec['status'],log=str(out/(key+'.log.gz')))
 if rec['status'] in ('accepted','refused'):
  z=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py','add',x['B'],x['context'],rec['status'],x['log'],'copyhelper'],stdin=subprocess.DEVNULL,capture_output=True,text=True,check=True);x['index_added']=json.loads(z.stdout)['added']
ident['records']=records;ident['verify_guest_after_sha256']=hashlib.sha256((S/'kprog/verify/verify_guest.py').read_bytes()).hexdigest();(R/'x86-identity.json').write_text(json.dumps(ident,indent=2)+'\n')
assert ident['verify_guest_sha256']==ident['verify_guest_after_sha256']
print('x86 first batch completed',flush=True)
