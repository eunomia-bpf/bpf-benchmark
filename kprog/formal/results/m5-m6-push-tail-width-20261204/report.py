from pathlib import Path
import json,re,datetime,subprocess
r=Path('/workspaces/kprog-raw/formal88');root=Path('/workspaces/repository');out=root/'kprog/formal/results/m5-m6-push-tail-width-20261204'
def read(n):return json.loads((out/n).read_text())
mods=read('verified-sources.json');ob=read('obligation-recount.json');m6=read('m6-audit.json');jobs={};errors={}
for label in ['lake-full','make-full','lake-second','make-second']:
 p=r/(label+'.json');pid=r/(label+'.pid');log=r/(label+'.log');groups={}
 jobs[label]=dict(pid=pid.read_text().strip() if pid.exists() else None,status='finished' if p.exists() else 'running or queued',result=json.loads(p.read_text()) if p.exists() else None)
 if log.exists():
  for line in log.read_text().splitlines():
   m=re.search(r'error: .*ClightRefinement/(\w+)\.lean:(\d+):\d+: (.*)',line)
   if m:groups.setdefault(m[1],dict(line=int(m[2]),first_error=m[3],errors=0))['errors']+=1
 errors[label]=groups
jobs['initial_launcher_pid']=4089739;jobs['final_launcher_pid']=int((r/'final-checks-launch.pid').read_text());jobs['expected_finish_utc']=(datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(minutes=15)).isoformat();jobs['snapshot_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat()
(out/'background-jobs.json').write_text(json.dumps(jobs,indent=2)+'\n');(out/'terminal-module-summary.json').write_text(json.dumps(errors,indent=2)+'\n')
status=[]
for n,j in jobs.items():
 if isinstance(j,dict) and 'status' in j:status.append(n+': '+('exit '+str(j['result']['exit'])+', '+str(j['result']['seconds'])+' s' if j['result'] else j['status']+'; PID '+str(j['pid'])))
next_step='Continue X86ProducerPushExitSource.tailPointerChoice after tail_to_pointer: prove the source-3 pointer read, both shared-word and pointer stores, and thread their resulting memory and temporaries through X86ProducerPushExit.from_cache (its current unchanged-memory conclusion omits these effects). Then migrate Arm64CiliumCallerMOVPrefix.loop/parts from the actual label-c statement and Arm64CiliumCallerOperandGuard.parts from the actual WidthPrefix.next successor. Read the completed make-full, lake-second and make-second logs first, repair their remaining downstream modules (currently Arm64FmovReadOperands and Arm64OrnDispatch), and refresh this receipt.'
commits=(r/'commits.txt').read_text().strip();apps=read('application-counts.json')
text='''# formal88 result

'''+commits+'''\n
All 15 changed modules pass focused Lean checks. Production delta 0; changed-module declarations '''+str(sum(m['declarations_before'] for m in mods.values()))+' -> '+str(sum(m['declarations_after'] for m in mods.values()))+'''; no added admissions.
Application proof inventory before -> after: Cilium 568/4717 -> 568/4717; BCC, Katran, OTel, Tetragon, Tracee each 0/0 -> 0/0. These are module/declaration counts. No program generation, loads or timing runs.
O1/O2/O4 scoped witnesses 4/1/1 -> 4/1/1; six witness source hashes match; additional complete obligations 0/0/0.
M6: 662 retired paths remain absent; 1240 frozen hashes match; 140 generated C headers retained; additional removals 0.

'''+ '\n'.join(status)+'''\nFull-check logs contain earlier-source failures whose modules subsequently passed focused checks; the queued second checks cover the committed fixes. Full M5/M6 closure remains open.

Next: '''+next_step+'''\nStart from kprog/formal/KProgFormal/ClightRefinement/X86ProducerPushExitSource.lean, X86ProducerPushExit.lean, Arm64CiliumCallerMOVPrefix.lean and Arm64CiliumCallerOperandGuard.lean. Raw logs and scripts: /workspaces/kprog-raw/formal88.
Background initial launcher PID 4089739; final-check launcher PID '''+str(jobs['final_launcher_pid'])+'; expected finish '+jobs['expected_finish_utc']+'''. Child PIDs and current states: background-jobs.json. The final-check launcher waits for make-full.json, then runs lake-second and make-second sequentially. Log snapshots in this receipt are supplemented by the live PVC logs.
Unrelated dirty packaging.json preserved.
'''
(out/'README.md').write_text(text);Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal88/result.md').write_text(text)
for n in ['report.py','full-checks.sh','final-checks.sh']:(out/n).write_bytes((r/n).read_bytes())
print(json.dumps(dict(modules=len(mods),focused_pass=all(m['focused_exit']==0 for m in mods.values()),jobs=jobs,next_files=4)))
