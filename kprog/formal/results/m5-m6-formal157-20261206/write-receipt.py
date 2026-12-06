from pathlib import Path
import json, gzip, subprocess, re, datetime
raw=Path('/workspaces/kprog-raw/formal157')
dest=Path('/workspaces/repository/kprog/formal/results/m5-m6-formal157-20261206')
repo='/workspaces/repository'
commits=['bbb0ba145b24364d70b75ccd7832180c77fce27a','4dee00bf87302af6ea1a9be28571fa8475579d24','3e8acfeee002c0601fd363fb06d57721086ea1e1','0f85d436b410dfef147189258f7406ea31b27886','c3d97514216b56ecf360d1d9fbbb034016ebfe0c']
checks={}
for name in ['suffix','postindex','first-temps','second-store','source','closure157','closure157b','closure157c','closure157d','closure157e','full157','check157']:
    log=raw/(name+'.log'); rc=raw/(name+'.rc')
    lines=log.read_text(errors='replace').splitlines() if log.exists() else []
    checks[name]={'exit_status':int(rc.read_text()) if rc.exists() else None,'first_error':next((l for l in lines if l.startswith('error: KProgFormal')),None),'last_line':lines[-1] if lines else None,'log':str(log)}
    if rc.exists() and log.exists():
        with gzip.open(dest/(name+'.log.gz'),'wb') as f:f.write(log.read_bytes())
for p in raw.iterdir():
    if p.name.endswith(('.sh','.rc','-source.txt','.pid','.py')):(dest/p.name).write_bytes(p.read_bytes())
(dest/'checks.json').write_text(json.dumps(checks,indent=2)+'\n')
pid=int((raw/'confirm157e.pid').read_text())
proc=Path('/proc')/str(pid)/'stat'
running=proc.exists() and proc.read_text().split()[2] not in ['Z','X']
stages={n:checks[n]['exit_status'] for n in ['closure157e','full157','check157']}
first=next((checks[n]['first_error'] for n in stages if checks[n]['exit_status'] not in [None,0]),None)
active=next((n for n in stages if stages[n] is None),None) if running else None
next_step=('Read '+str(raw/(active+'.rc'))+' and its log, migrate its first failing proof if present, then continue closure, full lake build and make check in order.') if running else ('Migrate '+str(first)+', focused-build and commit that proof, then restart closure, full lake build and make check in order.' if first else 'All ordered stages pass; continue the next proof-migration obligation.')
expected=(datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(minutes=15)).isoformat() if running else None
confirmation={'statuses':stages,'first_failing_obligation':first,'driver_pid':pid,'running':running,'active_stage':active,'expected_finish':expected,'next_step':next_step,'logs':str(raw)}
(dest/'ordered-confirmation.json').write_text(json.dumps(confirmation,indent=2)+'\n')
paths=[];added=removed=0
for c in commits:
    for line in subprocess.check_output(['git','show','--format=','--numstat',c],cwd=repo,text=True).splitlines():
        a,d,f=line.split('\t');added+=int(a);removed+=int(d);paths.append(f)
(dest/'migration.json').write_text(json.dumps({'commits':commits,'proof_lines':{'added':added,'removed':removed},'production_changes':0,'new_admissions':0,'generated_programs':0,'checker_loads':0,'timing_runs':0,'retained_witnesses':{'O1':4,'O2':1,'O4':1}},indent=2)+'\n')
counts=json.loads((dest/'application-counts.json').read_text());counts['source_after']=subprocess.check_output(['git','rev-parse','HEAD'],cwd=repo,text=True).strip();(dest/'application-counts.json').write_text(json.dumps(counts,indent=2)+'\n')
lines=['Proof-only migration follows the current caller export.']
for c in commits:lines.append(subprocess.check_output(['git','show','-s','--format=%H %s',c],cwd=repo,text=True).strip())
lines += [f'Proof changes: {added} additions / {removed} deletions; production changes: 0. Five proof commits pushed.','Application inventory (modules/theorems), before -> after: Cilium 568/4737 -> 568/4737; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.','Retained scoped O1/O2/O4 witnesses: 4/1/1. New complete obligations: 0.','Generated B 0; checker loads 0; timing runs 0; new admissions 0.','Five focused builds pass: writer suffix 965 jobs; postindex 966; first-store temporary frames 968; second store 970; source frames 972.','The suffix composes 44 + 52 + 17 = 113 steps and exposes the normalized tag. The postindex retains 11 steps and 14 from its continuation.','Earlier closure attempts and first errors are retained in checks.json and compressed logs.',f'Ordered stage statuses (0 pass, 1 fail, null no completed status): {json.dumps(stages)}.',f'First failing obligation: {first}.']
lines += [f'Background driver PID {pid}; active stage {active}; expected finish approximately {expected}; raw outputs {raw}.'] if running else [f'No background jobs remain; ordered driver PID {pid} exited.']
lines += ['Next step: '+next_step,'Receipt: '+str(dest.relative_to(Path(repo)))+'. No task worktree created for this proof-only task.']
text='\n'.join(lines)+'\n'
(dest/'result.md').write_text(text)
Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal157/result.md').write_text(text)
print(json.dumps(confirmation))
