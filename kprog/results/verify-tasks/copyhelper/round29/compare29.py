from pathlib import Path
import sys,csv,json,subprocess,hashlib,collections
sys.path.insert(0,'/workspaces/.agent-state/kprog-lanes/coordinator/tools')
from vindex import request_context
R=Path('/workspaces/kprog-raw/copyhelper29');W=Path('/var/tmp/kprog-worktrees/kprog-copyhelper29');T=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools')
existing=json.loads((R/'candidate29-comparisons.json').read_text()) if (R/'candidate29-comparisons.json').exists() else []
records={x['request']:x for x in existing}
index=list(csv.DictReader(open('/workspaces/kprog-raw/coordinator/vindex.tsv'),delimiter='\t'))
before={x['arch']+'/'+x['post']:x for x in json.loads(Path('/workspaces/kprog-raw/copyhelper/round6/before.json').read_text())}
for arch,req,gen,binary in [('arm64','requests.tsv','generated29','/workspaces/kprog-raw/azcopy4/bin/verify-b')]:
 binary_hash=hashlib.sha256(Path(binary).read_bytes()).hexdigest()
 for line in (R/req).read_text().splitlines():
  row=line.split('\t');key=row[0]+'-'+row[2];d=R/gen/key
  if key in records or not (d/'gen.json').exists():continue
  g=json.loads((d/'gen.json').read_text())
  record=dict(request=key,post=row[2],app=row[1],arch=arch,source_commit=g['source_commit'],before=before.get(arch+'/'+row[2],{'before':'refused'})['before'])
  if g['status']!='generated':
   record.update(status='generation-error',error=g['error']);records[key]=record;continue
  b=d/('trusted_'+arch+'.bpf.o');prior=sorted([v for v in index if v['request']==key],key=lambda v:v['time'],reverse=True)
  if not prior:raise RuntimeError('no prior '+key)
  old=prior[0];previous_context=json.loads(old['context']);shape=previous_context['inner_shapes']
  inner=R/('inner-'+arch);inner.mkdir(exist_ok=True);(inner/(key+'.json')).write_text(json.dumps(shape)+'\n')
  ctx=request_context(row,json.loads((d/'artifacts.json').read_text()),binary_hash,shape,previous_context['globals'])
  cp=R/'contexts29'/(key+'.json');cp.parent.mkdir(exist_ok=True);cp.write_text(json.dumps(ctx,indent=2)+'\n')
  comparison=subprocess.check_output(['python3',str(T/'bsame.py'),old['object'],str(b)],stdin=subprocess.DEVNULL,text=True).strip()
  p=subprocess.run(['python3',str(T/'vindex.py'),'lookup',str(b),str(cp)],stdin=subprocess.DEVNULL,capture_output=True,text=True)
  if p.returncode not in (0,1):raise RuntimeError(p.stdout+p.stderr)
  record.update(B=str(b),context=str(cp),recent_retained_B=old['object'],recent_retained_verdict=old['verdict'],comparison=comparison,index_rc=p.returncode,index=json.loads(p.stdout),request_line=line,verify_b=binary)
  if p.returncode==0:
   v=json.loads(p.stdout);record.update(status=v['verdict'],log=v['log'],mode='retained-verdict')
  else:record.update(status='pending-first-load',mode='changed-B-or-context')
  records[key]=record
  (R/'candidate29-comparisons.json').write_text(json.dumps(list(records.values()),indent=2)+'\n')
(R/'candidate29-comparisons.json').write_text(json.dumps(list(records.values()),indent=2)+'\n')
print('records',len(records),'verdicts',dict(collections.Counter(x['status'] for x in records.values())),'comparisons',dict(collections.Counter(x.get('comparison','error').split()[0].split(':')[0] for x in records.values())))
for x in records.values():
 if x['status']=='pending-first-load':print(x['arch'],x['post'],x['comparison'])
