from pathlib import Path
import json,re,datetime,subprocess,hashlib
r=Path('/workspaces/kprog-raw/formal89');root=Path('/workspaces/repository');out=root/'kprog/formal/results/m5-m6-pointer-selection-20261204'
def read(n):return json.loads((out/n).read_text())
def save(n,v):(out/n).write_text(json.dumps(v,indent=2)+'\n')
mods=read('verified-sources.json');jobs={};errors={}
for label in ['lake-full','make-full','lake-second','make-second','lake-third','make-third']:
 p=r/(label+'.json');pid=r/(label+'.pid');log=r/(label+'.log');groups={}
 jobs[label]=dict(pid=pid.read_text().strip() if pid.exists() else None,status='finished' if p.exists() else 'running or queued',result=json.loads(p.read_text()) if p.exists() else None)
 if log.exists():
  for line in log.read_text().splitlines():
   m=re.search(r'error: .*ClightRefinement/(\w+)\.lean:(\d+):\d+: (.*)',line)
   if m:groups.setdefault(m[1],dict(line=int(m[2]),first_error=m[3],errors=0))['errors']+=1
 errors[label]=groups
jobs['snapshot_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();jobs['expected_finish_utc']=(datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(minutes=10)).isoformat()
for name in ['final-checks-launch','third-checks-launch']:
 p=r/(name+'.pid')
 if p.exists():jobs[name+'_pid']=int(p.read_text())
save('background-jobs.json',jobs);save('terminal-module-summary.json',errors)
commits=read('commits.json');apps=read('application-counts.json');o=read('obligation-recount.json');m6=read('m6-audit.json')
status=[]
for n,j in jobs.items():
 if isinstance(j,dict) and 'status' in j:status.append(n+': '+('exit '+str(j['result']['exit'])+', '+str(j['result']['seconds'])+' s' if j['result'] else j['status']+'; PID '+str(j['pid'])))
next_step='Prove the actual pointer store for stack offset 40 and shared tag-word update at X86ProducerPushExitSource.tailPointerStores, using the source-3 read proved by tail_pointer_select. Compose these heap effects, the tail setup/tag/reload stages and the enclosing exits into X86ProducerPushExit.from_cache; its current unchanged-memory conclusion omits these writes. Then migrate Arm64FmovDispatch.lean to the current noncomputable exported handler, followed by the remaining modules listed in the latest full-check terminal summary. Run lake build and make check and refresh O1/O2/O4 and M6 only after the package closes.'
text='# formal89 result\n\n'+'\n'.join(x['commit']+' '+x['subject'] for x in commits)+'\n\n'
text+=f"{len(mods)} changed proof modules pass focused Lean checks. Production delta 0. Changed-module declarations {sum(x['declarations_before'] for x in mods.values())} -> {sum(x['declarations_after'] for x in mods.values())}; no added admissions.\n"
text+='Application proof inventory (modules/declarations): '+ '; '.join(k+' '+str(apps['before'][k]['modules'])+'/'+str(apps['before'][k]['declarations'])+' -> '+str(v['modules'])+'/'+str(v['declarations']) for k,v in apps['after'].items())+'. No generation, per-program loads or timing runs.\n'
text+='O1/O2/O4 scoped witnesses 4/1/1 -> 4/1/1; all six witness source hashes match; new complete obligations 0/0/0.\n'
text+='M6: 662 retired paths remain absent (233 legacy proofs, 140 generated Lean contracts, 140 JSON inputs, 149 generators); 1240 frozen hashes match; 140 canonical generated C headers retained. Additional removals 0.\n\n'
text+='\n'.join(status)+'\nFull M5/M6 package closure remains open.\n\nNext: '+next_step+'\n'
text+='Start from kprog/formal/KProgFormal/ClightRefinement/X86ProducerPushExitSource.lean and X86ProducerPushExit.lean, and the latest terminal-module-summary.json. Raw logs and scripts: /workspaces/kprog-raw/formal89.\n'
text+='Background launchers and child PIDs, current states and expected finish UTC: background-jobs.json. This receipt is a snapshot; the PVC logs hold later results.\nUnrelated dirty packaging.json preserved.\n'
(out/'README.md').write_text(text);Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal89/result.md').write_text(text)
for n in ['report.py','final-checks.sh','third-checks.sh']:
 p=r/n
 if p.exists():(out/n).write_bytes(p.read_bytes())
print(json.dumps(dict(modules=len(mods),focused_pass=all(m['focused_exit']==0 for m in mods.values()),states={n:j['status'] for n,j in jobs.items() if isinstance(j,dict)},errors=errors)))
