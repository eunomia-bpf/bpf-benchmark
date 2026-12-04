from pathlib import Path
import json,re,datetime,subprocess
r=Path('/workspaces/kprog-raw/formal90');root=Path('/workspaces/repository');out=root/'kprog/formal/results/m5-m6-tail-stores-20261204'
def read(n):return json.loads((out/n).read_text())
def save(n,v):(out/n).write_text(json.dumps(v,indent=2)+'\n')
now=datetime.datetime.now(datetime.timezone.utc);jobs={};errors={}
labels=['lake-full','make-full','lake-second','make-second','lake-third','make-third','lake-final','make-final','tag-body2','memset-loop','resource','mov-provider','provider']
for label in labels:
 p=r/(label+'.json');pid=r/(label+'.pid');log=r/(label+'.log')
 if not p.exists() and not pid.exists():continue
 jobs[label]=dict(pid=pid.read_text().strip() if pid.exists() else None,status='finished' if p.exists() else 'running',result=json.loads(p.read_text()) if p.exists() else None)
 groups={}
 if log.exists():
  for line in log.read_text().splitlines():
   m=re.search(r'error: .*ClightRefinement/(\w+)\.lean:(\d+):\d+: (.*)',line)
   if m:groups.setdefault(m[1],dict(line=int(m[2]),first_error=m[3],errors=0))['errors']+=1
 errors[label]=groups
jobs['snapshot_utc']=now.isoformat();jobs['expected_finish_utc']=(now+datetime.timedelta(minutes=10)).isoformat() if any(v.get('status')=='running' for v in jobs.values() if isinstance(v,dict)) else None
for name in ['third-launch','final-launch']:
 p=r/(name+'.pid')
 if p.exists():jobs[name+'_pid']=int(p.read_text())
save('background-jobs.json',jobs);save('terminal-module-summary.json',errors)
mods=read('verified-sources.json');apps=read('application-counts.json');o=read('obligation-recount.json');m6=read('m6-audit.json');commits=read('commits.json')
next_step='Compose tail_pointer_write_execute and tail_tag_body_execute with the slot-5 branch and its genuine loop exits, then compose the skipped slots, tail prefix/tag/RSP stages into X86ProducerPushExit.from_cache. The volatile pointer builtin requires CC.Star; InternalRun excludes Sbuiltin states. Thread the resulting heap, access equality and frontier through X86ProducerPushDeallocate.execute and X86ProducerPushReturn.from_cache; the current result.after conclusion omits these writes. Continue from the latest terminal-module-summary.json for remaining ARM64 migrations, then rerun lake build and make check.'
text='# formal90 result\n\n'+'\n'.join(x['commit']+' '+x['subject'] for x in commits)+'\n\n'
text+=f"Proof modules: {len(mods)}; focused exits: "+', '.join(n+'='+str(v['focused_exit']) for n,v in mods.items())+'. Production delta 0. Added admissions 0.\n'
text+=f"Changed-module declarations {sum(x['declarations_before'] for x in mods.values())} -> {sum(x['declarations_after'] for x in mods.values())}.\n"
text+='Application proof inventory (modules/declarations): '+'; '.join(k+' '+str(apps['before'][k]['modules'])+'/'+str(apps['before'][k]['declarations'])+' -> '+str(v['modules'])+'/'+str(v['declarations']) for k,v in apps['after'].items())+'. No generation, per-program loads or timing runs.\n'
text+='O1/O2/O4 scoped witnesses 4/1/1 -> 4/1/1; matching source hashes '+str(sum(w['same_source'] for w in o['witnesses']))+'/'+str(len(o['witnesses']))+'; new complete obligations 0/0/0.\n'
text+='M6 retired paths absent '+str(sum(v['listed']-len(v['still_present']) for v in m6['categories'].values()))+'; frozen hashes matching '+str(m6['frozen_files']-len(m6['changed_frozen']))+'/'+str(m6['frozen_files'])+'; canonical C headers '+str(m6['canonical_c_headers'])+'; additional removals 0.\n\n'
for n,j in jobs.items():
 if isinstance(j,dict):text+=n+': '+('exit '+str(j['result']['exit'])+', '+str(j['result']['seconds'])+' s' if j['result'] else 'running; PID '+str(j['pid']))+'\n'
text+='\nFull M5/M6 package closure remains open.\nNext: '+next_step+'\n'
text+='Start files: kprog/formal/KProgFormal/ClightRefinement/X86ProducerPushExitSource.lean, X86ProducerPushExit.lean, X86ProducerPushDeallocate.lean, X86ProducerPushReturn.lean.\n'
text+='Raw logs/scripts: /workspaces/kprog-raw/formal90. Background jobs and expected finish UTC: background-jobs.json. Unrelated dirty packaging.json preserved.\n'
(out/'README.md').write_text(text);Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal90/result.md').write_text(text)
for n in ['report.py','final-checks.sh','third-checks.sh','normalize-check.sh','last-focused.sh','terminal-focused.sh','tag-body-check.sh']:
 p=r/n
 if p.exists():(out/n).write_bytes(p.read_bytes())
print(json.dumps(dict(modules=len(mods),focused_pass=all(v['focused_exit']==0 for v in mods.values()),errors=errors,states={n:j['status'] for n,j in jobs.items() if isinstance(j,dict)})))
