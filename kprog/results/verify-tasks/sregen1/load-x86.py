from pathlib import Path
import csv,json,subprocess,collections,datetime,hashlib,os
R=Path('/workspaces/kprog-raw/sregen1');W=Path('/var/tmp/kprog-worktrees/kprog-sregen1');T=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools')
S=json.loads((R/'selection.json').read_text());rows={r['request_context']:r['request_row'] for r in S['selection']}
rec=json.loads((R/'records.json').read_text());picks=[x.copy() for x in rec.values() if x['arch']=='x86' and x['status']=='changed-B-ready-for-first-load']
phase='x86-load-'+datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ');out=R/phase;out.mkdir()
assert (W/'kprog/verify/verify_guest.py').read_bytes()==Path('/workspaces/repository/kprog/verify/verify_guest.py').read_bytes()
def call(*a):return subprocess.run(list(map(str,a)),stdin=subprocess.DEVNULL,capture_output=True,text=True)
def save():(R/(phase+'-records.json')).write_text(json.dumps(picks,indent=2)+'\n')
queue=[]
for x in picks:
 p=call('python3',T/'vindex.py','claim',x['B'],x['context'],'sregen1');x['claim_rc']=p.returncode;x['claim_output']=p.stdout.strip()
 if p.returncode==0:
  v=json.loads(p.stdout);x.update(status=v['verdict'],mode='retained-index-at-claim',log=v['log'],retained_index=v)
 elif p.returncode==1:x.update(status='claimed-awaiting-first-load');queue.append(x)
 elif p.returncode==3:x['status']='claim-busy'
 else:x.update(status='claim-error',error=(p.stdout+p.stderr)[-500:])
 save()
if queue:
 req=R/(phase+'.tsv');req.write_text(''.join('\t'.join(rows[x['key']])+'\n' for x in queue))
 env=dict(os.environ,REQ=str(req),INNER=str(R/'inner-x86'),CPUS='8-19',VCPUS='3')
 with (R/(phase+'-guest.log')).open('xb') as log:
  p=subprocess.Popen(['bash',str(W/'kprog/verify/run_guest.sh'),'3',str(R/'gen-x86'),str(out)],stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,env=env)
  (R/'x86-guest.pid').write_text(str(p.pid)+'\n');rc=p.wait()
 (R/(phase+'-guest.exit')).write_text(str(rc)+'\n')
 for x in queue:
  jp=out/(x['key']+'.json');lp=out/(x['key']+'.log.gz')
  if not jp.exists():x.update(status='claimed-load-output-missing',guest_exit=rc);save();continue
  v=json.loads(jp.read_text());x.update(status=v['status'],log=str(lp),guest_result=v)
  if v['status'] in ('accepted','refused'):
   p=call('python3',T/'vindex.py','add',x['B'],x['context'],v['status'],lp,'sregen1');x['add_rc']=p.returncode;x['add_output']=p.stdout.strip()
   if p.returncode:x['status']='verdict-awaiting-index-add'
   p=call('python3',T/'vlog.py',lp);x['log_summary']=p.stdout.strip()
  save()
(R/'x86-load.finished').write_text(datetime.datetime.now(datetime.timezone.utc).isoformat()+'\n')
print(phase,dict(collections.Counter(x['status'] for x in picks)),flush=True)
