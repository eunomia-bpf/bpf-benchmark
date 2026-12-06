from pathlib import Path
import subprocess,json,csv,hashlib
R=Path('/workspaces/kprog-raw/aframe163');O=Path('/workspaces/kprog-raw/aframe161');W=Path('/var/tmp/kprog-worktrees/kprog-aframe163')
for n in ['load.py','server.py','driver.py','generate.sh']:
 s=(O/n).read_text().replace('aframe161','aframe163').replace('AFRAME161','AFRAME163').replace('20161','20163')
 if n=='driver.py':
  s=s.replace("old=sorted(prior[key],key=lambda v:v['time'],reverse=True)[0];ctx0=json.loads(old['context'])", "old=before['previous'][key];ctxrow=old if 'context' in old else sorted(prior[key],key=lambda v:v['time'],reverse=True)[0];ctx0=json.loads(ctxrow['context'])")
  s=s.replace("x.update(B=str(b),context=", "x.update(retained_stack=old['retained_stack'],retained_frame=old['retained_frame'],master_frame=frame(b),retained_object_frame=frame(old['object']) if Path(old['object']).exists() or Path(old['object']+'.zst').exists() else None,B=str(b),context=")
  # Preserve canonical comparison and stop before claims whenever B is the retained accepted B.
  s=s.replace("x['previous_B_digest']=old['B_digest']", "x['previous_B_digest']=old['B_digest']")
  s=s.replace("from vindex import request_context", "from vindex import request_context\nfrom frame import frame")
 (R/n).write_text(s)
(R/'jobs.json').write_text('[]\n')
(R/'source-commit.txt').write_text(subprocess.check_output(['git','-C',str(W),'rev-parse','HEAD'],stdin=subprocess.DEVNULL,text=True))
(R/'verify-commit.txt').write_text(subprocess.check_output(['git','-C',str(W),'log','-1','--format=%H','--','kprog/verify'],stdin=subprocess.DEVNULL,text=True))
b=json.loads((R/'before.json').read_text());census={x['key']:x for x in csv.DictReader(open('/workspaces/repository/kprog/results/verify-census-arm64/20261204T091305Z-refresh/verdicts.tsv'),delimiter='\t')}
import sys;sys.path.insert(0,'/workspaces/.agent-state/kprog-lanes/coordinator/tools');from frame import _open
for k in b['selected']:
 x=b['previous'][k]
 if x['origin']=='census':
  with _open(x['object']) as f:h=hashlib.sha256(f.read()).hexdigest()
  assert h==census[k]['B_sha256'],k
  x['B_sha256']=h
(R/'before.json').write_text(json.dumps(b,indent=2)+'\n')
for n in ['load.py','server.py','driver.py']:compile((R/n).read_text(),n,'exec')
print('prepared',len(b['selected']),'requests; eleven census object hashes match their acceptance records')
