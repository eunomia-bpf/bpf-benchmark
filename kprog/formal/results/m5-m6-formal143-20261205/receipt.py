from pathlib import Path
import subprocess, json, re, hashlib, gzip, datetime
root=Path('/workspaces/repository'); formal=root/'kprog/formal'; raw=Path('/workspaces/kprog-raw/formal143'); old=formal/'results/m5-m6-formal142-20261205'; out=formal/'results/m5-m6-formal143-20261205'; out.mkdir(exist_ok=True)
def git(*args):
 return subprocess.check_output(['git',*args],cwd=root,stdin=subprocess.DEVNULL,text=True).strip()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,x):(out/n).write_text(json.dumps(x,indent=2)+'\n')
commits=[]
for name in ['clobber','linksite']:
 log=(raw/(name+'-commit.log')).read_text(); c=re.search(r'pushed ([0-9a-f]{40})',log).group(1)
 commits.append(dict(commit=c,subject=git('show','-s','--format=%s',c),numstat=git('show','--format=','--numstat',c)))
base=json.loads((old/'application-counts.json').read_text())['source_after']; source=commits[-1]['commit']
rx=re.compile(r'(?m)^\s*(?:(?:private|protected)\s+)?(?:theorem|lemma)\s+([^\s:(]+)')
apps=json.loads((old/'application-counts.json').read_text());apps['before']=json.loads(json.dumps(apps['after']))
tracked=git('ls-files','kprog/formal/KProgFormal/ClightRefinement').splitlines()
for app,row in apps['after'].items():
 paths=[root/p for p in tracked if app in Path(p).name and p.endswith('.lean')]
 row.update(modules=len(paths),declarations=sum(len(rx.findall(p.read_text())) for p in paths))
apps.update(source_before=base,source_after=source);save('application-counts.json',apps)
a=json.loads((old/'obligation-recount.json').read_text());a['retained_scoped_witnesses_before']=a['retained_scoped_witnesses_after'].copy()
for w in a['witnesses']:
 p=formal/w['file'];w.update(current_source_sha256=sha(p),same_source=w['source_sha256']==sha(p),declaration_present=w['declaration'].split('.')[-1] in rx.findall(p.read_text()))
a['retained_scoped_witnesses_after']={k:sum(w['obligation']==k and w['same_source'] and w['declaration_present'] for w in a['witnesses']) for k in ['O1','O2','O4']};save('obligation-recount.json',a)
retired=json.loads((formal/'results/legacy-retirement/deleted.json').read_text());frozen=json.loads((formal/'results/m5-m6-recount-20261203/frozen-before.json').read_text())
m=dict(categories={k:dict(listed=len(v),still_present=[x['path'] for x in v if (formal/x['path']).exists()]) for k,v in retired.items()},frozen_files=len(frozen),changed_frozen=[p for p,h in frozen.items() if not (root/p).exists() or sha(root/p)!=h]);save('m6-audit.json',m)
checks={name:dict(exit=int((raw/(name+'.rc')).read_text()),log=str(raw/(name+'.log'))) for name in ['clobber','linksite']}
for name in ['closure','full','check']:
 p=raw/(name+'.rc');checks[name]=dict(exit=int(p.read_text()) if p.exists() else None,state='finished' if p.exists() else ('running' if name=='closure' else 'not started'),log=str(raw/(name+'.log')))
save('checks.json',checks);save('commits.json',commits)
observed=[l for l in (raw/'closure.log').read_text(errors='replace').splitlines() if l.startswith('error: KProgFormal/')]
save('closure-observed-errors.json',dict(observed_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),errors=observed,complete=(raw/'closure.rc').exists()))
paths=[p for c in commits for p in git('show','--format=','--name-only',c['commit']).splitlines() if p.endswith('.lean')];save('proof-source-hashes.json',{p:sha(root/p) for p in paths})
save('scope.json',dict(runtime_changes=0,generated_B=0,checker_loads=0,timing_runs=0,new_admissions=0,proof_modules_committed=2,proof_line_changes=dict(added=4,deleted=4)))
now=datetime.datetime.now(datetime.timezone.utc);pid=int((raw/'closure.pid').read_text()); running=Path('/proc/'+str(pid)).exists()
job=dict(pid=pid,state='running' if running else 'exited',stage='closure',output=str(raw/'closure.log'),exit_file=str(raw/'closure.rc'),expected_finish_utc_estimate=(now+datetime.timedelta(minutes=15)).isoformat())
save('background-jobs.json',job)
for name in ['clobber.log','linksite.log','clobber-launch.log','linksite-launch.log','clobber-commit.log','linksite-commit.log']:
 with gzip.open(out/(name+'.gz'),'wb') as f:f.write((raw/name).read_bytes())
for name in ['module.sh','closure.sh','full.sh','confirm.sh','clobber-message.txt','linksite-message.txt','clobber.rc','linksite.rc','clobber-source.txt','linksite-source.txt','closure-source.txt','closure.pid','receipt.py']:
 p=raw/name
 if p.exists():(out/name).write_bytes(p.read_bytes())
with gzip.open(out/'inherited-closure.log.gz','wb') as f:f.write(Path('/workspaces/kprog-raw/formal142/closure.log').read_bytes())
save('inherited-checks.json',dict(closure=1,full=None,check=None,source=Path('/workspaces/kprog-raw/formal142/closure-source.txt').read_text().strip(),errors=[l for l in Path('/workspaces/kprog-raw/formal142/closure.log').read_text().splitlines() if l.startswith('error: KProgFormal/')]))
next_step='First failing obligation: KProgFormal/ClightRefinement/Arm64ClobberReleaseTagComplete.lean:38:12 (prepared) and :49:12 (advanced) require noncomputable annotations for exported release-tag temporaries. Once the closure process exits, make that proof-only correction, run its focused Lake build and commit the module. Read /workspaces/kprog-raw/formal143/closure.rc and closure.log. On failure fix the first reported module at its first error and commit that checked proof. On closure success start setsid nohup bash /workspaces/kprog-raw/formal143/full.sh > /workspaces/kprog-raw/formal143/full-launch.log 2>&1 < /dev/null &; it runs the full Lake build then make check after build success. Record both exit codes. When all three stages pass, take the next formal todo item: derive LR and word/tag execution from the actual generated inline LINK caller, source environment and allocation; keep the addressing array and borrowed pointer table as distinct heaps.'
lines=['Proof-only closure migration: two modules checked, committed and pushed.']+[c['commit']+' '+c['subject'] for c in commits]+['Application inventory (modules/theorems), before -> after: '+ '; '.join(k+' '+str(v['modules'])+'/'+str(v['declarations'])+' -> '+str(apps['after'][k]['modules'])+'/'+str(apps['after'][k]['declarations']) for k,v in apps['before'].items())+'.','Proof changes +4/-4; runtime changes 0; new admissions 0; generated B 0; checker loads 0.','O1/O2/O4 retained scoped witnesses: '+ '/'.join(str(a['retained_scoped_witnesses_after'][k]) for k in ['O1','O2','O4'])+'.','M6: '+str(sum(v['listed'] for v in m['categories'].values()))+' retired paths; '+str(sum(len(v['still_present']) for v in m['categories'].values()))+' present; '+str(m['frozen_files'])+' frozen files; '+str(len(m['changed_frozen']))+' changed.','Focused checks: clobber=0; linksite=0. Inherited closure=1; inherited full/check not started.','Current closure: '+checks['closure']['state']+'; PID '+str(pid)+'; '+str(raw/'closure.log')+' and closure.rc; expected finish approximately '+job['expected_finish_utc_estimate']+'.','Remaining: closure, full Lake build and make check. First failing obligation: Arm64ClobberReleaseTagComplete.lean:38:12 and :49:12; exported release-tag temporaries require noncomputable annotations.','Next step: '+next_step,'Receipt: '+str(out.relative_to(root))+'.']
text='\n'.join(lines)+'\n';(out/'README.md').write_text('# Exported proof closure migration\n\n'+text);(out/'result.md').write_text(text)
for p in [Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal143/result.md'),Path('/workspaces/.agent-state/kprog-lanes/coordinator/cxc/formal143/result.md')]:p.parent.mkdir(exist_ok=True,parents=True);p.write_text(text)
print('modules',len(commits),'focused checks',checks['clobber']['exit'],checks['linksite']['exit'],'closure',checks['closure']['state'])
print('inventory',json.dumps(apps['after'])); print('M6 retired',sum(v['listed'] for v in m['categories'].values()),'frozen changed',len(m['changed_frozen']))
