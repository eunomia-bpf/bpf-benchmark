import json,sys,subprocess,os
from pathlib import Path
r=Path('/workspaces/kprog-raw/xhelparg14'); rows=Path(sys.argv[1]).read_text().splitlines(); batch=sys.argv[2]
idx=json.load(open('/workspaces/repository/kprog/results/verify-census-x86/20261203T2231Z/retained-index.json'))
# Add the immediately preceding task's loaded candidates, whose receipt uses separate run directories.
for v in Path('/workspaces/kprog-raw/xhelparg12').glob('round*/verdicts/*.json'):
 d=json.load(open(v)); obj=v.parent.parent/'gen'/v.stem/'trusted_x86.bpf.o'
 if obj.exists() and d.get('status') in ('accepted','refused'):
  idx.append(dict(post=d['key'].split('-post-')[-1].join(['post-','']),object=str(obj),status=d['status'],loader_json=str(v),mtime=v.stat().st_mtime,receipt='kprog/results/verify-tasks/xhelparg13'))
for v in (r/'verdicts').glob('*.json'):
 d=json.load(open(v)); obj=r/'gen'/v.stem/'trusted_x86.bpf.o'
 if obj.exists() and d.get('status') in ('accepted','refused'):
  idx.append(dict(post='post-'+d['key'].split('-post-')[-1],object=str(obj),status=d['status'],loader_json=str(v),mtime=v.stat().st_mtime,receipt='kprog/results/verify-tasks/xhelparg14'))
for parent in [r/'base', *sorted(r.glob('round[0-9]*'))]:
 for v in (parent/'verdicts').glob('*.json'):
  d=json.load(open(v)); obj=parent/'gen'/v.stem/'trusted_x86.bpf.o'
  if obj.exists() and d.get('status') in ('accepted','refused'):
   idx.append(dict(post='post-'+d['key'].split('-post-')[-1],object=str(obj),status=d['status'],loader_json=str(v),mtime=v.stat().st_mtime,receipt='kprog/results/verify-tasks/xhelparg14'))
# The prior task's explicit accepted baselines also include q9evfW's scalar-lane candidate.
for b in json.load(open('/workspaces/repository/kprog/results/verify-tasks/xhelparg13/evidence/baselines.json')):
 v=Path(b['old_verdict']);idx.append(dict(post=b['post'],object=b['old'],status=b['before'],loader_json=str(v),mtime=v.stat().st_mtime,receipt='kprog/results/verify-tasks/xhelparg13'))
sys.argv=['bsame','--digest'];ns={};exec(compile(Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py').read_text(),'bsame.py','exec'),ns);canon=ns['canon']
records=[];changed=[]
for line in rows:
 row=line.split('\t');post=row[2];new=Path(os.environ.get('GEN_DIR',str(r/'gen')))/(row[0]+'-'+post)/'trusted_x86.bpf.o'; digest,_=canon(str(new))
 old=sorted([x for x in idx if x['post']==post],key=lambda x:x['mtime'],reverse=True); assert old,post
 cmp=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py',old[0]['object'],str(new)],capture_output=True,text=True,check=True,stdin=subprocess.DEVNULL)
 match=None;digests=[]
 for x in old:
  od,_=canon(x['object']);digests.append(dict(object=x['object'],digest=od,status=x['status']))
  if od==digest and match is None: match=x
 p=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py',str(Path(old[0]['object']).with_name('trusted_x86.proof.o')),str(new.with_name('trusted_x86.proof.o'))],capture_output=True,text=True,check=True,stdin=subprocess.DEVNULL)
 assert p.stdout.startswith('same '),(post,p.stdout)
 rec=dict(post=post,app=row[1],new=str(new),digest=digest,latest=old[0],comparison=cmp.stdout.strip(),P=p.stdout.strip(),retained_match=match,checked=digests)
 if not match: changed.append(line)
 records.append(rec); print(post,rec['comparison'],'retained='+str(match['status'] if match else None),flush=True)
(r/(batch+'-comparisons.json')).write_text(json.dumps(records,indent=2)+'\n');(r/(batch+'-changed.tsv')).write_text('\n'.join(changed)+ ('\n' if changed else ''))
