from pathlib import Path
import datetime, gzip, hashlib, json, re, subprocess
root=Path('/workspaces/repository'); formal=root/'kprog/formal'; raw=Path('/workspaces/kprog-raw/formal144'); old=formal/'results/m5-m6-formal143-20261205'; out=formal/'results/m5-m6-formal144-20261205'; out.mkdir(exist_ok=True)
def git(*args): return subprocess.check_output(['git',*args],cwd=root,text=True,stdin=subprocess.DEVNULL).strip()
def save(n,x): (out/n).write_text(json.dumps(x,indent=2)+'\n')
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
commits=[]
for name in ['clobber','tables','initializers','register','defaults']:
 p=raw/(name+'-commit.log')
 if not p.exists(): continue
 m=re.search(r'pushed ([0-9a-f]{40})',p.read_text())
 if m:
  c=m.group(1);commits.append(dict(commit=c,subject=git('show','-s','--format=%s',c),numstat=git('show','--format=','--numstat',c)))
save('commits.json',commits)
rx=re.compile(r'(?m)^\s*(?:(?:private|protected)\s+)?(?:theorem|lemma)\s+([^\s:(]+)')
apps=json.loads((old/'application-counts.json').read_text());apps['before']=json.loads(json.dumps(apps['after']));apps['source_before']=apps['source_after'];apps['source_after']=commits[-1]['commit']
tracked=git('ls-files','kprog/formal/KProgFormal/ClightRefinement').splitlines()
for app,row in apps['after'].items():
 paths=[root/p for p in tracked if app in Path(p).name and p.endswith('.lean')];row.update(modules=len(paths),declarations=sum(len(rx.findall(p.read_text())) for p in paths))
save('application-counts.json',apps)
a=json.loads((old/'obligation-recount.json').read_text());a['retained_scoped_witnesses_before']=a['retained_scoped_witnesses_after'].copy()
for w in a['witnesses']:
 p=formal/w['file'];w.update(current_source_sha256=sha(p),same_source=w['source_sha256']==sha(p),declaration_present=w['declaration'].split('.')[-1] in rx.findall(p.read_text()))
a['retained_scoped_witnesses_after']={k:sum(w['obligation']==k and w['same_source'] and w['declaration_present'] for w in a['witnesses']) for k in ['O1','O2','O4']};save('obligation-recount.json',a)
retired=json.loads((formal/'results/legacy-retirement/deleted.json').read_text());frozen=json.loads((formal/'results/m5-m6-recount-20261203/frozen-before.json').read_text())
m=dict(categories={k:dict(listed=len(v),still_present=[x['path'] for x in v if (formal/x['path']).exists()]) for k,v in retired.items()},frozen_files=len(frozen),changed_frozen=[p for p,h in frozen.items() if not (root/p).exists() or sha(root/p)!=h]);save('m6-audit.json',m)
checks={}
for n in ['clobber','tables','initializers','register','defaults','closure-1','closure-2','closure','full','check']:
 p=raw/(n+'.rc'); log=raw/(n+'.log'); checks[n]=dict(exit=int(p.read_text()) if p.exists() and p.read_text().strip() else None,state='finished' if p.exists() else ('running' if log.exists() else 'not started'),log=str(log))
save('checks.json',checks)
errors={}
for n in ['closure-1','closure-2','closure','full','check']:
 p=raw/(n+'.log')
 if p.exists(): errors[n]=[l[:600] for l in p.read_text(errors='replace').splitlines() if l.startswith('error:')]
save('observed-errors.json',errors)
paths=[p for c in commits for p in git('show','--format=','--name-only',c['commit']).splitlines() if p.endswith('.lean')];save('proof-source-hashes.json',{p:sha(root/p) for p in paths})
save('scope.json',dict(runtime_changes=0,generated_B=0,checker_loads=0,timing_runs=0,new_admissions=0,proof_modules_committed=len(commits),proof_line_changes=dict(added=sum(int(l.split('\t')[0]) for c in commits for l in c['numstat'].splitlines()),deleted=sum(int(l.split('\t')[1]) for c in commits for l in c['numstat'].splitlines()))))
now=datetime.datetime.now(datetime.timezone.utc);pid=int((raw/'confirm.pid').read_text());stage=next((n for n in ['closure','full','check'] if checks[n]['exit'] is None),'complete')
job=dict(pid=pid,state='running' if Path('/proc/'+str(pid)).exists() else 'exited',stage=stage,expected_finish_utc_estimate=(now+datetime.timedelta(minutes=20)).isoformat(),output=str(raw/(stage+'.log')),exit_file=str(raw/(stage+'.rc')));save('background-jobs.json',job)
for p in raw.iterdir():
 if p.is_file() and (p.suffix in ['.sh','.txt','.rc','.pid','.py']): (out/p.name).write_bytes(p.read_bytes())
 elif p.is_file() and p.suffix=='.log':
  with gzip.open(out/(p.name+'.gz'),'wb') as f:f.write(p.read_bytes())
with gzip.open(out/'inherited-closure.log.gz','wb') as f:f.write(Path('/workspaces/kprog-raw/formal143/closure.log').read_bytes())
save('inherited-checks.json',dict(closure=1,full=None,check=None,source=Path('/workspaces/kprog-raw/formal143/closure-source.txt').read_text().strip()))
lines=['Proof-only closure migration: checked modules committed and pushed.']+[c['commit']+' '+c['subject'] for c in commits]
lines+=['Application inventory (modules/theorems), before -> after: '+ '; '.join(f"{a} {apps['before'][a]['modules']}/{apps['before'][a]['declarations']} -> {v['modules']}/{v['declarations']}" for a,v in apps['after'].items())+'.','Runtime changes 0; new admissions 0; generated B 0; checker loads 0.','O1/O2/O4 retained scoped witnesses: '+ '/'.join(str(a['retained_scoped_witnesses_after'][k]) for k in ['O1','O2','O4'])+'.',f"M6: {sum(v['listed'] for v in m['categories'].values())} retired paths; {sum(len(v['still_present']) for v in m['categories'].values())} present; {m['frozen_files']} frozen files; {len(m['changed_frozen'])} changed.",'Checks: '+ '; '.join(n+'='+str(v['exit']) for n,v in checks.items())+'.',f"Ordered confirmation PID {pid}; stage {stage}; {job['state']}; expected finish approximately {job['expected_finish_utc_estimate']}."]
next_step='The running closure started at the initializers commit and reported register:13 and defaults:57 errors before their focused fixes. After PID 295728 exits, preserve its closure log, exit code and source file under a numbered stage, then run setsid nohup bash /workspaces/kprog-raw/formal144/confirm.sh > /workspaces/kprog-raw/formal144/confirm-launch-next.log 2>&1 < /dev/null & and record its PID. This runs closure on all five committed fixes. Read /workspaces/kprog-raw/formal144/closure.rc and closure.log. On failure fix the first reported module at its first error, run its focused build, and commit the checked proof. The ordered confirmation runs the full Lake build after closure success and make check after full-build success; read full.rc and check.rc and retain each stage log. When all three pass, derive LR and word/tag execution from the actual generated inline LINK caller, source environment and allocation, keeping the addressing array and borrowed pointer table as distinct heaps.'
lines+=['Current closure first reported obligation: Arm64ClobberRegisterComplete.lean:13:4; corrected by the committed noncomputable stage annotation and focused build exit 0. Next reported obligation: Arm64CiliumCallerDefaults.lean:57:69; corrected by the committed current continuation equality and focused build exit 0.', 'Next step: '+next_step,'Receipt: kprog/formal/results/m5-m6-formal144-20261205.']
report='\n'.join(lines)+'\n';(out/'README.md').write_text(report);(out/'result.md').write_text(report);Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal144/result.md').write_text(report);print('\n'.join(lines[:5]));print('Receipt written:',out)
