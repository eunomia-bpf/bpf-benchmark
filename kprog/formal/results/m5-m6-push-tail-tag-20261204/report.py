from pathlib import Path
import json,re,subprocess,datetime
r=Path('/workspaces/kprog-raw/formal87');root=Path('/workspaces/repository');out=root/'kprog/formal/results/m5-m6-push-tail-tag-20261204'
def read(n):return json.loads((out/n).read_text())
checks=read('checks.json');commits=read('commits.json');mods=read('verified-sources.json');ob=read('obligation-recount.json');m6=read('m6-audit.json')
status=[];jobs={};errors={}
for n in ['lake-second','make-second']:
 p=r/(n+'.json');d=json.loads(p.read_text()) if p.exists() else {};pid=r/(n+'.pid')
 jobs[n]=dict(pid=pid.read_text().strip() if pid.exists() else None,status='finished' if p.exists() else 'running or queued',result=d)
 status.append(n+': '+('exit '+str(d['exit'])+', '+str(d['seconds'])+' s' if d else 'running or queued'))
 log=r/(n+'.log');groups={}
 if log.exists():
  for l in log.read_text().splitlines():
   m=re.search(r'error: .*ClightRefinement/(\w+)\.lean:(\d+):\d+: (.*)',l)
   if m:groups.setdefault(m[1],dict(line=int(m[2]),first_error=m[3],errors=0))['errors']+=1
 errors[n]=groups
jobs['launcher_pid']=4073909
jobs['expected_finish_utc']=(datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(minutes=15)).isoformat()
(out/'background-jobs.json').write_text(json.dumps(jobs,indent=2)+'\n')
(out/'terminal-module-summary.json').write_text(json.dumps(errors,indent=2)+'\n')
next_step='Continue X86ProducerPushExitSource.tailAfterTag after tail_tag_execute and tail_tag_scalar: prove the original RSP pointer reload, width_effective call, pointer selection, shared-word and pointer stores; thread the resulting temps and memory through X86ProducerPushExit.from_cache. Its old unchanged-heap conclusion omits those effects.'
remaining='; '.join(n+':'+str(v['line']) for n,v in errors.get('lake-second',{}).items())
text='# formal87 result\n\n'+'\n'.join(c['commit']+' '+c['subject'] for c in commits)+'\n\n'
text+='Twelve changed modules pass focused Lean checks. Production delta 0; changed-module theorem declarations 132 -> 136; no added admissions.\n'
text+='Application proof inventory before -> after: Cilium 568/4717 -> 568/4717; BCC, Katran, OTel, Tetragon, Tracee each 0/0 -> 0/0. No program generation, loads or timing runs.\n'
text+='O1/O2/O4 scoped witnesses 4/1/1 -> 4/1/1; all six witness source hashes match; additional complete obligations 0/0/0.\n'
text+='M6: 662 retired paths remain absent; 1240 frozen hashes match; 140 generated C headers retained; additional removals 0.\n\n'
text+='Initial full checks: lake-full exit 1, make-full exit 2. Later checks: '+'; '.join(status)+'.\n'
text+='Latest downstream failures: '+remaining+'. Full M5/M6 closure remains open.\n\nNext: '+next_step+'\n'
text+='Then repair the downstream modules named above and continue lake build and make check. Start from kprog/formal/KProgFormal/ClightRefinement/X86ProducerPushExitSource.lean and X86ProducerPushExit.lean; logs and scripts are under /workspaces/kprog-raw/formal87.\n'
text+='Background launcher PID 4073909; child PIDs and expected finish UTC are in background-jobs.json. Read the completed lake-second/make-second logs before launching another full check.\n'
text+='Unrelated dirty packaging.json and other writers preserved.\n'
(out/'README.md').write_text(text)
p=Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal87/result.md');p.write_text(text)
print(json.dumps(dict(proof_commits=len(commits),focused_modules=len(mods),focused_pass=all(v['focused_exit']==0 for v in mods.values()),status=status,remaining=list(errors.get('lake-second',{})))))
