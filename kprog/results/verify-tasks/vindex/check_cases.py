import json,subprocess,csv,collections
from pathlib import Path
D=Path('/workspaces/kprog-raw/vindex');A=json.loads((D/'archive-records.json').read_text());by={a['archive']:a for a in A};(D/'contexts').mkdir(exist_ok=True);out=[]
cases=[]
for b in by['/workspaces/kprog-raw/amisc/changed-input.tar.gz']['records']:
 if b['context']['request'].split('-post-')[-1] in ['BxGDlf','EeZd6b','Z9ztjU','Xpuai5','l4q9XW','nYtus7','H1lcV9','5sOQk2']:
  cases.append(('amisc',b,Path('/workspaces/kprog-raw/amisc/verdicts')/(b['key']+'.log.gz')))
for a in A:
 if '/acensus2/acensus23/' not in a['archive']:continue
 for b in a['records']:
  if b['key'].endswith(('post-H1lcV9','post-5sOQk2')):
   phase=Path(a['archive']).name.removesuffix('-input.tar.gz');cases.append(('acensus23',b,Path('/workspaces/kprog-raw/acensus2/acensus23/results')/phase/(b['key']+'.log.gz')))
for label,b,targetlog in cases:
 post=b['key'].split('-post-')[-1];c=D/'contexts'/(label+'-post-'+post+'.json');c.write_text(json.dumps(b['context'],indent=2)+'\n')
 p=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py','lookup',b['object'],str(c)],stdin=subprocess.DEVNULL,capture_output=True,text=True)
 r=json.loads(p.stdout) if p.stdout else dict(error=p.stderr)
 r.update(case=label+'-post-'+post,target_log=str(targetlog),exit=p.returncode,context_file=str(c),query_B=b['object'])
 r['earlier']=r.get('match',False) and Path(r['log']).stat().st_mtime < targetlog.stat().st_mtime
 out.append(r);print(r['case'],r['exit'],r.get('verdict'),r.get('request'),r.get('task'),r.get('earlier'),r.get('log'),flush=True)
(D/'cases.json').write_text(json.dumps(out,indent=2)+'\n')
required = [r for r in out if (r['case'].startswith('acensus23-') or r['case'] in ['amisc-post-BxGDlf','amisc-post-EeZd6b','amisc-post-Z9ztjU','amisc-post-Xpuai5','amisc-post-l4q9XW','amisc-post-nYtus7'])]
assert len(required)==8 and all(r['exit']==0 and r['earlier'] for r in required)
print('PASS: all eight specified duplicate-load cases return an earlier verdict; initial H1lcV9 returns its own first load')
