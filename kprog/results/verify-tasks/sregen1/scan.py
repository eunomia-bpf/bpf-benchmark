from pathlib import Path
import csv,json,subprocess,collections,hashlib,datetime,re,io
R=Path('/workspaces/kprog-raw/sregen1');T=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools')
S=json.loads((R/'selection.json').read_text())
def run(*args):
 return subprocess.run(list(map(str,args)),stdin=subprocess.DEVNULL,capture_output=True,text=True)
old_records=json.loads((R/'records.json').read_text()) if (R/'records.json').exists() else {}
for path in sorted(R.glob('x86-load-*-records.json')):
 for loaded in json.loads(path.read_text()):
  if loaded['status'] in ('accepted','refused'):
   loaded['mode']='one-changed-B-load' if loaded.get('guest_result') else loaded.get('mode','retained-index')
   old_records[loaded['key']]=loaded
  elif loaded['status']=='claim-busy':
   p=run('python3',T/'vindex.py','lookup',loaded['B'],loaded['context'])
   if p.returncode==0:
    v=json.loads(p.stdout);loaded.update(status=v['verdict'],mode='retained-index-after-reservation',log=v['log'],retained_index=v)
    q=run('python3',T/'vlog.py',v['log']);loaded['log_summary']=q.stdout.strip()
   old_records[loaded['key']]=loaded
records={}
for row in S['selection']:
 a=row['arch'];key=row['request_context'];old=row['prior_index'];d=R/('gen-'+a)/key
 x=dict(arch=a,request=row['request'],key=key,application=row['application'],classification=row['first_refusal_class'],source_commit=S['source_commit'],previous_B=old['object'],previous_B_digest=old['B_digest'],previous_verdict=old['verdict'],previous_log=old['log'],prior_index=old,status='generation-running',B=str(d/f'trusted_{a}.bpf.o'),generation=str(d/'gen.json'))
 if (d/'gen.json').exists():
  if key in old_records and old_records[key]['status'] not in ('generation-running','generation-error','scan-error'):
   records[key]=old_records[key];continue
  try:
   g=json.loads((d/'gen.json').read_text());x.update(source_commit=g['source_commit'],generation_status=g['status'],generation_seconds=g.get('seconds'))
   if g['status']!='generated':x.update(status='generation-error',error=g.get('error_head',''));records[key]=x;continue
   p=run('python3',T/'bsame.py',old['object'],x['B'])
   if p.returncode:raise RuntimeError((p.stderr+p.stdout)[-500:])
   x['comparison']=p.stdout.strip()
   p=run('python3',T/'bsame.py','--digest',x['B']);assert p.returncode==0,p.stderr
   x['B_digest']=p.stdout.split()[0]
   if x['comparison'].startswith('same '):
    x.update(status=old['verdict'],mode='same-retained-B',log=old['log'],index_key=old['key'])
   else:
    binary=Path('/workspaces/kprog-raw/verify-arm64-20261202/bin/verify-b' if a=='arm64' else '/workspaces/kprog-raw/verify-separate-20261201/bin/verify-b')
    bh=hashlib.sha256(binary.read_bytes()).hexdigest();ctx0=json.loads(old['context'])
    import sys
    sys.path.insert(0,str(T))
    from vindex import request_context
    shape=ctx0['inner_shapes'];inner=R/('inner-'+a);inner.mkdir(exist_ok=True)
    (inner/(key+'.json')).write_text(json.dumps(shape)+'\n')
    context=request_context(row['request_row'],json.loads((d/'artifacts.json').read_text()),bh,shape,ctx0['globals'])
    cp=R/'contexts'/(key+'.json');cp.parent.mkdir(exist_ok=True);cp.write_text(json.dumps(context,indent=2)+'\n');x['context']=str(cp)
    p=run('python3',T/'vindex.py','lookup',x['B'],cp);x['lookup_rc']=p.returncode
    if p.returncode==0:
     v=json.loads(p.stdout);x.update(status=v['verdict'],mode='retained-index',log=v['log'],index_key=v['key'],retained_index=v)
    elif p.returncode==1:x.update(status='changed-B-needs-frame-check-and-first-load',mode='changed-B')
    else:raise RuntimeError((p.stderr+p.stdout)[-500:])
   if x.get('log'):
    p=run('python3',T/'vlog.py',x['log']);x['log_summary']=p.stdout.strip()
  except Exception as e:x.update(status='scan-error',error=str(e)[-500:])
 records[key]=x
(R/'records.json').write_text(json.dumps(records,indent=2)+'\n')
print('snapshot',datetime.datetime.now(datetime.timezone.utc).isoformat(),dict(collections.Counter(x['status'] for x in records.values())))
for a in ('x86','arm64'):
 print(a,dict(collections.Counter(x['status'] for x in records.values() if x['arch']==a)))
