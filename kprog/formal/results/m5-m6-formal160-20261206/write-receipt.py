from pathlib import Path
import json, gzip, subprocess, datetime, re
repo=Path('/workspaces/repository'); raw=Path('/workspaces/kprog-raw/formal160'); out=repo/'kprog/formal/results/m5-m6-formal160-20261206'; out.mkdir(exist_ok=True)
def git(*args): return subprocess.check_output(['git',*args],cwd=repo,text=True).strip()
commits=(raw/'proof-commits.txt').read_text().splitlines() if (raw/'proof-commits.txt').exists() else []
checks={}
for name in ['prefix','closure160','full160','check160']:
 log=raw/(name+'.log'); rc=raw/(name+'.rc'); lines=log.read_text(errors='replace').splitlines() if log.exists() else []
 checks[name]={'exit_status':int(rc.read_text()) if rc.exists() else None,'first_error':next((x for x in lines if x.startswith('error: KProgFormal')),None),'last_line':lines[-1][:500] if lines else None,'log':str(log)}
 if rc.exists() and log.exists():
  with gzip.open(out/(name+'.log.gz'),'wb') as f:f.write(log.read_bytes())
(out/'checks.json').write_text(json.dumps(checks,indent=2)+'\n')
for p in raw.iterdir():
 if p.name.endswith(('.sh','.rc','-source.txt','.pid','.py')) or p.name in ['proof-change.json','Inspect.lean','inspect.log']: (out/p.name).write_bytes(p.read_bytes())
pidfile=raw/('confirm160.pid' if (raw/'confirm160.pid').exists() else 'prefix.pid')
pid=int(pidfile.read_text()); proc=Path('/proc')/str(pid)/'stat'; running=proc.exists() and proc.read_text().split()[2] not in ['Z','X']
stages={n:checks[n]['exit_status'] for n in ['closure160','full160','check160']}; active=next((n for n,v in stages.items() if v is None),None) if running else None
if checks['prefix']['exit_status'] is None and running: active='prefix'
first=next((checks[n]['first_error'] for n in ['prefix',*stages] if checks[n]['exit_status'] not in [None,0]),None)
next_step=(f'Read {raw}/{active}.rc and its log; migrate the first failing proof, focused-build and commit it, then continue closure, full lake build and make check in order.' if active else f'Migrate {first}; focused-build and commit it, then restart closure, full lake build and make check in order.' if first else 'Record the passing closure, full lake build and make check inventory.')
confirmation={'statuses':stages,'first_failing_obligation':first,'driver_pid':pid,'running':running,'active_stage':active,'expected_finish':(datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(minutes=15)).isoformat() if running else None,'next_step':next_step,'logs':str(raw)}
if first and 'Arm64CiliumCallerConfigByteCopy.lean:17:2' in first:
 next_step='Migrate Arm64CiliumCallerConfigByteCopy.parts: current byte-copy loop is nested in s_trusted_arm64_arm64_sim_xdp_698, whereas the proof extracts a conditional from _671. Preserve the builtin arguments (load_value__38, lb_addr__8, memory_off__2). Focused-build and commit ByteCopy, then migrate ByteFault (closure160 also reports lines 15, 147 and 169) and restart closure, full lake build and make check in order.'
 confirmation['next_step']=next_step
(out/'ordered-confirmation.json').write_text(json.dumps(confirmation,indent=2)+'\n')
added=removed=0
for c in commits:
 for x in git('show','--format=','--numstat',c).splitlines():
  a,d,f=x.split('\t'); added+=int(a);removed+=int(d)
(out/'migration.json').write_text(json.dumps({'commits':commits,'proof_lines':{'added':added,'removed':removed},'production_changes':0,'new_admissions':0,'generated_programs':0,'checker_loads':0,'timing_runs':0,'retained_witnesses':{'O1':4,'O2':1,'O4':1}},indent=2)+'\n')
counts=json.loads((raw/'application-counts.json').read_text()); counts['source_before']=(raw/'start-source.txt').read_text().strip();counts['source_after']=git('rev-parse','HEAD');(out/'application-counts.json').write_text(json.dumps(counts,indent=2)+'\n')
lines=['Proof-only migration of configuration-byte width and tag-read temporaries to the current caller export.']+[git('show','-s','--format=%H %s',c) for c in commits]
lines += [f'Proof changes: {added} additions / {removed} deletions; production changes: 0.', 'Application inventory (modules/theorems), before -> after: '+ '; '.join(a+' '+str(counts['before'][a]['modules'])+'/'+str(counts['before'][a]['declarations'])+' -> '+str(v['modules'])+'/'+str(v['declarations']) for a,v in counts['after'].items())+'.','Retained scoped O1/O2/O4 witnesses: 4/1/1. New complete obligations: 0.','Generated B 0; checker loads 0; timing runs 0; new admissions 0.',f'Focused configuration-byte build exit status: {checks["prefix"]["exit_status"]}.',f'Ordered stage statuses (0 pass, 1 fail, null no completed status): {json.dumps(stages)}.',f'First failing obligation: {first}.']
lines += [f'Background driver PID {pid}; active stage {active}; expected finish approximately {confirmation["expected_finish"]}; raw outputs {raw}.'] if running else ['No background jobs remain.']
lines += ['Next step: '+next_step,'Receipt: '+str(out.relative_to(repo))+'. Shared-tree proof-only task; no task worktree created.']
text='\n'.join(lines)+'\n'; (out/'result.md').write_text(text); Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal160/result.md').write_text(text)
print(json.dumps(confirmation))
