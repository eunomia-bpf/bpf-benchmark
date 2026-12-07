import json,csv,subprocess,concurrent.futures as cf,hashlib,re,sys
from pathlib import Path
from btf_mapping import mapping
R=Path('/workspaces/kprog-raw/vfhist3');a=json.loads((R/'inventory.json').read_text());checks=json.loads((R/'current-checks.json').read_text());lookup=json.loads((R/'retained-lookups.json').read_text());out={}
for x in a:
 if x['latest_indexed'] and x['latest_indexed']['task']=='xtable4' and x['status']!='retained-acceptance':x['owners'].append({'line':'xtable','evidence':'/workspaces/.agent-state/kprog-lanes/coordinator/cx/xtable5/prompt.md'});x['status']='owned'
 if x['post']=='post-8wjan3' and x['status']!='retained-acceptance':x['owners']=[{'line':'xpair','evidence':'kprog/results/verify-tasks/xpair13/result.md'}]
 if x['post'] in ['post-fg2gAp','post-vGBOlO'] and x['status']!='retained-acceptance':x['owners']=[{'line':'copyhelper','evidence':'/workspaces/.agent-state/kprog-lanes/coordinator/cx/copyhelper182/prompt.md'}]
 if x['key'] in checks:
  c=checks[x['key']];x['refresh']=c
  if c.get('status')=='accepted':x['status']='retained-acceptance'
  elif c.get('status')=='same':x['status']='current-refusal'
  elif c.get('status')=='refused':x['status']='current-refusal'
 x['lookup']=lookup.get(x['key'])
boundaries={'post-2kO4j3':('0x16b3','0x1727','kprog/results/verify-tasks/xscalarmem16/result.md'),'post-BGAWas':('0xf18','0xf8c','kprog/results/verify-tasks/xrange7/causes.md'),'post-ZnDwkv':('0x13f8','0x146c','kprog/results/verify-tasks/xrange7/causes.md'),'post-ymB6y0':('0x109d','0x1111','kprog/results/verify-tasks/xrange7/causes.md')}
def one(x):
 c=x.get('refresh',{});o=x['latest_indexed'];log=c.get('log') or (o['log'] if o else None)
 if x['status']=='retained-acceptance' and 'refresh' not in x:return x['key'],None
 if not log:return x['key'],{'error':'no retained log'}
 p=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vlog.py',log],stdin=subprocess.DEVNULL,capture_output=True,text=True);z={'vlog':p.stdout.strip(),'exit':p.returncode,'log':log}
 cols=p.stdout.strip().split('\t');ix=next((int(t[1:]) for t in cols if re.fullmatch('B[0-9]+',t)),None)
 B=c.get('B') or (o['object'] if o else '')
 if ix is not None:
  try:z['BTF']=mapping(B,ix)
  except Exception as e:z['mapping_error']=str(e)
 if x['post'] in boundaries:
  sub,call,path=boundaries[x['post']];z['P_mapping']={'subtract_pc':sub,'memset_pc':call,'evidence':path,'cause':'signed count minus two can remain negative before zero extension into the native memset length'}
  art=R/'gen'/x['key']/'artifacts.json'
  if art.exists():
   proof=Path(json.loads(art.read_text())['native_proof_object']);z['P_mapping']['proof_sha256']=hashlib.sha256(proof.read_bytes()).hexdigest()
 return x['key'],z
with cf.ThreadPoolExecutor(3) as pool:out=dict(pool.map(one,a))
(R/'instruction-evidence.json').write_text(json.dumps({k:v for k,v in out.items() if v},indent=2));(R/'final-inventory.json').write_text(json.dumps(a,indent=2))
from collections import Counter
print('status',dict(Counter(x['status'] for x in a)),'mapped',len([v for v in out.values() if v]))
