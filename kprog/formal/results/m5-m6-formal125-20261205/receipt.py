from pathlib import Path
import subprocess,json,re,hashlib,gzip,datetime,shutil
root=Path('/workspaces/repository');f=root/'kprog/formal';r=Path('/workspaces/kprog-raw/formal125');o=f/'results/m5-m6-formal125-20261205';o.mkdir(exist_ok=True);prior=f/'results/m5-m6-formal124-20261205'
def git(*a):return subprocess.check_output(['git',*a],cwd=root,text=True,stdin=subprocess.DEVNULL).strip()
def save(n,v):(o/n).write_text(json.dumps(v,indent=2)+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
rx=re.compile(r'(?m)^\s*(?:(?:private|protected)\s+)?(?:theorem|lemma)\s+([^\s:(]+)')
head=git('rev-parse','HEAD');base=(r/'base.txt').read_text().strip();commits=list(dict.fromkeys((r/'commits.txt').read_text().split()));paths=sorted(set(p for c in commits for p in git('show','--format=','--name-only',c).splitlines() if p.endswith('.lean')))
save('commits.json',[dict(commit=c,subject=git('show','-s','--format=%s',c),numstat=git('show','--format=','--numstat',c)) for c in commits]);save('proof-source-hashes.json',{p:sha(root/p) for p in paths})
apps=json.loads((prior/'application-counts.json').read_text());apps['before']=json.loads(json.dumps(apps['after']));tracked=git('ls-files','kprog/formal/KProgFormal/ClightRefinement').splitlines()
for app,row in apps['after'].items():
 ps=[root/p for p in tracked if app in Path(p).name and p.endswith('.lean')];row.update(modules=len(ps),declarations=sum(len(rx.findall(p.read_text())) for p in ps))
apps.update(source_before=base,source_after=head);save('application-counts.json',apps)
a=json.loads((prior/'obligation-recount.json').read_text());a['retained_scoped_witnesses_before']=a['retained_scoped_witnesses_after'].copy()
for w in a['witnesses']:
 p=f/w['file'];w.update(current_source_sha256=sha(p),same_source=w['source_sha256']==sha(p),declaration_present=w['declaration'].split('.')[-1] in rx.findall(p.read_text()))
a['retained_scoped_witnesses_after']={k:sum(w['obligation']==k and w['same_source'] and w['declaration_present'] for w in a['witnesses']) for k in ['O1','O2','O4']};save('obligation-recount.json',a)
retired=json.loads((f/'results/legacy-retirement/deleted.json').read_text());frozen=json.loads((f/'results/m5-m6-recount-20261203/frozen-before.json').read_text());m=dict(categories={k:dict(listed=len(v),still_present=[x['path'] for x in v if (f/x['path']).exists()]) for k,v in retired.items()},frozen_files=len(frozen),changed_frozen=[p for p,h in frozen.items() if not (root/p).exists() or sha(root/p)!=h],canonical_c_headers=len(list((f/'generated').glob('*.h'))),additional_removals=0,cleanup_log='kprog/docs/cleanup-log.md:393; prior retirement entries apply');save('m6-audit.json',m)
checks={p.stem:dict(exit=int(p.read_text().strip()),log=str(p.with_suffix('.log'))) for p in r.glob('*.rc')};save('checks.json',checks)
closurelogs=sorted(r.glob('closure*.log'),key=lambda p:p.stat().st_mtime);last=closurelogs[-1] if closurelogs else None;errors=[l for l in last.read_text().splitlines() if l.startswith('error: KProgFormal/')] if last else []
patch=git('diff','--unified=0',base,head,'--',*paths);adds=[l[1:] for l in patch.splitlines() if l.startswith('+') and not l.startswith('+++')];save('self-review.json',dict(scope='Lean proof migration and receipts only',production_changes=0,generated_programs=0,checker_loads=0,timing_runs=0,new_admissions=sum(bool(re.search(r'\b(sorry|admit|axiom|unsafe)\b',l)) for l in adds),proof_paths=paths,proof_delta=git('diff','--numstat',base,head,'--',*paths),unrelated_dirty_preserved='kprog/formal/results/m5-cilium-caller-export/packaging.json'))
for p in r.glob('*'):
 if p.suffix in ['.sh','.py','.json','.txt','.pid','.rc','.lean'] and p.name!='base.txt':shutil.copyfile(p,o/p.name)
 if p.suffix=='.log':
  with gzip.open(o/(p.name+'.gz'),'wb') as z:z.write(p.read_bytes())
status=dict(source=head,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),checks=checks,latest_closure_log=str(last),latest_errors=errors,background_pid=(r/'full.pid').read_text().strip() if (r/'full.pid').exists() else None,full_build='started' if (r/'full.log').exists() else 'not started',make_check='started' if (r/'check.log').exists() else 'not started');save('final-status.json',status)
save('background-jobs.json', {'abi5': {'pid':(r/'abi5.pid').read_text().strip(), 'log':str(r/'abi5.log'), 'exit_file':str(r/'abi5.rc'), 'status':(r/'abi5.rc').read_text().strip() if (r/'abi5.rc').exists() else 'running', 'expected_finish_utc':'2026-12-05T14:30:00Z (estimate)', 'candidate':'kprog/formal/KProgFormal/ClightRefinement/Arm64MemsetAbiRead.lean', 'saved_candidate':str(r/'Arm64MemsetAbiRead-candidate.lean'), 'patch':str(r/'abi-read-candidate.patch')}})
shutil.copyfile(r/'abi-read-candidate.patch',o/'abi-read-candidate.patch')
print('proof commits',len(commits),'apps',apps['after'],'obligations',a['retained_scoped_witnesses_after']);print('M6 retired',sum(len(v) for v in retired.values()),'remaining',sum(len(v['still_present']) for v in m['categories'].values()),'frozen changed',len(m['changed_frozen']));print('latest errors',len(errors),'checks',{k:v['exit'] for k,v in checks.items()})
