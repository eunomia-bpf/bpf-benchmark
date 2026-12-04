from pathlib import Path
import json,subprocess,os,time,hashlib,collections,sys
R=Path('/workspaces/kprog-raw/copyhelper/round6');W=Path('/var/tmp/kprog-worktrees/kprog-copyhelper6');T=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools')
phase=sys.argv[1]
print('starting',phase,flush=True)
subprocess.run(['python3',str(R/'compare.py')],check=True,stdin=subprocess.DEVNULL)
records=json.loads((R/'comparisons.json').read_text());selected=[]
for x in records:
 if x['arch']!='x86' or x['status']!='pending-first-load':continue
 p=subprocess.run(['python3',str(T/'vindex.py'),'claim',x['B'],x['context'],'copyhelper6'],capture_output=True,text=True,stdin=subprocess.DEVNULL)
 x.update(claim_rc=p.returncode,claim=p.stdout.strip())
 if p.returncode==0:
  v=json.loads(p.stdout);x.update(status=v['verdict'],log=v['log'],mode='retained-at-claim');continue
 if p.returncode==3:continue
 if p.returncode!=1:raise RuntimeError(p.stdout+p.stderr)
 x['status']='claimed-for-first-load';selected.append(x['request_line'])
(R/'comparisons.json').write_text(json.dumps(records,indent=2)+'\n')
req=R/(phase+'-first-load.tsv');req.write_text(''.join(x+'\n' for x in selected))
identity=dict(source_commit=(R/'source-commit.txt').read_text().strip(),verify_commit=subprocess.check_output(['git','-C',str(W),'log','-1','--format=%H','--','kprog/verify'],text=True).strip(),verify_guest_sha256=hashlib.sha256((W/'kprog/verify/verify_guest.py').read_bytes()).hexdigest(),requests=selected,verify_b_sha256=hashlib.sha256(Path('/workspaces/kprog-raw/verify-separate-20261201/bin/verify-b').read_bytes()).hexdigest())
(R/(phase+'-identity.json')).write_text(json.dumps(identity,indent=2)+'\n')
print('claimed',len(selected),flush=True)
if selected:
 script=(W/'kprog/verify/run_guest.sh').read_text().replace('/workspaces/repository/kprog/verify/verify_guest.py',str(R/'verify_guest-copyhelper6.py'))
 launch=R/'run-x86-guest.sh';launch.write_text(script)
 env=dict(os.environ,REQ=str(req),INNER=str(R/'inner-x86'),MEM='3G',VCPUS='2',CPUS='8-19')
 with (R/(phase+'-guest.log')).open('w') as f:
  p=subprocess.run(['bash',str(launch),'1',str(R/'gen-x86'),str(R/'verdicts')],env=env,stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT)
 (R/(phase+'-load.rc')).write_text(str(p.returncode)+'\n');print('guest exit',p.returncode,flush=True)
for x in records:
 if x['arch']!='x86' or x['status']!='claimed-for-first-load':continue
 vpath=R/'verdicts'/(x['request']+'.json')
 if not vpath.exists():continue
 v=json.loads(vpath.read_text());log=R/'verdicts'/(x['request']+'.log.gz')
 if v['status'] not in ('accepted','refused'):raise RuntimeError(str(v))
 p=subprocess.run(['python3',str(T/'vindex.py'),'add',x['B'],x['context'],v['status'],str(log),'copyhelper6'],capture_output=True,text=True,stdin=subprocess.DEVNULL,check=True)
 x.update(status=v['status'],log=str(log),mode='first-changed-B-load',index_added=json.loads(p.stdout)['added'])
# Preserve arm64 observations added concurrently after the launch snapshot.
latest=json.loads((R/'comparisons.json').read_text());bykey={x['request']:x for x in records if x['arch']=='x86'}
latest=[bykey.get(x['request'],x) for x in latest]
(R/'comparisons.json').write_text(json.dumps(latest,indent=2)+'\n')
print(dict(collections.Counter(x['status'] for x in latest)),flush=True)
(R/(phase+'-driver.rc')).write_text('0\n')
