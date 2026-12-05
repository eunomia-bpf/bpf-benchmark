from pathlib import Path
import subprocess,time,json,traceback
R=Path('/workspaces/kprog-raw/arange82');W='/var/tmp/kprog-worktrees/kprog-arange82';start=time.time()
def write(x):
 (R/'completion.json').write_text(json.dumps(x,indent=2)+'\n')
try:
 while not (R/'submission-exit.txt').exists():
  if (R/'pipeline.done').exists() and ((R/'generation-exit.txt').read_text().strip()!='0' or (R/'comparison-exit.txt').read_text().strip()!='0'):raise RuntimeError('generation/comparison failed')
  if time.time()-start>2100:raise RuntimeError('generation or submission not finished within35min')
  time.sleep(10)
 assert (R/'submission-exit.txt').read_text().strip()=='0'
 jobs=json.loads((R/'jobs.json').read_text())
 while any(not (R/(j['phase']+'-verdicts.json')).exists() for j in jobs):
  if time.time()-start>2400:raise RuntimeError('first-load collection not finished within40min')
  time.sleep(10)
 records=json.loads((R/'load-records.json').read_text())
 for j in jobs:
  for v in json.loads((R/(j['phase']+'-verdicts.json')).read_text()):
   if v.get('verdict'):next(x for x in records if x['request']==v['request']).update(v)
 (R/'final-records.json').write_text(json.dumps(records,indent=2)+'\n')
 gain=any(x.get('verdict')=='accepted' or any(json.loads(x.get(k) or '{}').get('verdict')=='accepted' for k in ['lookup','claim']) for x in records)
 action='land' if gain else 'drop'
 with (R/'worktree-finalize.log').open('xb') as log:
  p=subprocess.run(['bash','/workspaces/.agent-state/kprog-lanes/coordinator/wt.sh',action,'arange82'],stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
 assert p.returncode==0,'worktree '+action+' failed'
 write({'done':True,'gain':gain,'action':action,'candidate':'e1180741c0','next':'If landed, generate the nineteen others; otherwise inspect each indexed first verdict and choose the next measured lowering step.','finished_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())})
except Exception:
 write({'done':False,'error':traceback.format_exc(),'next':'Inspect pipeline, submission and collection logs; retain claims with no verdict and do not repeat completed loads.'})
 raise
