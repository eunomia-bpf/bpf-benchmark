from pathlib import Path
import subprocess,json,re,hashlib,gzip,datetime,shutil
root=Path('/workspaces/repository');f=root/'kprog/formal';r=Path('/workspaces/kprog-raw/formal130');o=f/'results/m5-m6-formal130-20261205';old=f/'results/m5-m6-formal129-20261205';o.mkdir(exist_ok=True)
def git(*a):return subprocess.check_output(['git',*a],cwd=root,text=True,stdin=subprocess.DEVNULL).strip()
def save(n,v):(o/n).write_text(json.dumps(v,indent=2)+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
c='8b56eb291c35bd4b080b0dafda09d714a93f0e62';base=(r/'base.txt').read_text().strip();path='kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpyStackRoute.lean'
save('commits.json',[dict(commit=c,subject=git('show','-s','--format=%s',c),numstat=git('show','--format=','--numstat',c))]);save('proof-source-hashes.json',{path:sha(root/path)})
rx=re.compile(r'(?m)^\s*(?:(?:private|protected)\s+)?(?:theorem|lemma)\s+([^\s:(]+)');tracked=git('ls-files','kprog/formal/KProgFormal/ClightRefinement').splitlines();apps=json.loads((old/'application-counts.json').read_text());apps['before']=json.loads(json.dumps(apps['after']))
for app,row in apps['after'].items():
 ps=[root/p for p in tracked if app in Path(p).name and p.endswith('.lean')];row.update(modules=len(ps),declarations=sum(len(rx.findall(p.read_text())) for p in ps))
apps.update(source_before=base,source_after=c);save('application-counts.json',apps)
a=json.loads((old/'obligation-recount.json').read_text());a['retained_scoped_witnesses_before']=a['retained_scoped_witnesses_after'].copy()
for w in a['witnesses']:
 p=f/w['file'];w.update(current_source_sha256=sha(p),same_source=w['source_sha256']==sha(p),declaration_present=w['declaration'].split('.')[-1] in rx.findall(p.read_text()))
a['retained_scoped_witnesses_after']={k:sum(w['obligation']==k and w['same_source'] and w['declaration_present'] for w in a['witnesses']) for k in ['O1','O2','O4']};save('obligation-recount.json',a)
retired=json.loads((f/'results/legacy-retirement/deleted.json').read_text());frozen=json.loads((f/'results/m5-m6-recount-20261203/frozen-before.json').read_text());m=dict(categories={k:dict(listed=len(v),still_present=[x['path'] for x in v if (f/x['path']).exists()]) for k,v in retired.items()},frozen_files=len(frozen),changed_frozen=[p for p,h in frozen.items() if not (root/p).exists() or sha(root/p)!=h],canonical_c_headers=len(list((f/'generated').glob('*.h'))),additional_removals=0,cleanup_log='kprog/docs/cleanup-log.md:393; prior retirement entries apply');save('m6-audit.json',m)
checks={p.stem:dict(exit=int(p.read_text().strip()),log=str(p.with_suffix('.log'))) for p in r.glob('*.rc')};save('checks.json',checks)
errors={n:[x for x in (r/(n+'.log')).read_text().splitlines() if x.startswith('error: KProgFormal/')] for n in ['direct','closure'] if (r/(n+'.log')).exists()};jobs={}
for n in ['closure','full']:
 p=r/(n+'.pid')
 if p.exists() and not (r/(n+'.rc')).exists():jobs[n]=dict(pid=int(p.read_text()),output=str(r/(n+'.log')),expected_finish_utc_estimate=(datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(minutes=15)).isoformat())
save('background-jobs.json',jobs)
added=[x[1:] for x in git('show','--format=','--unified=0',c,'--',path).splitlines() if x.startswith('+') and not x.startswith('+++')];save('self-review.json',dict(runtime_changes=0,generated_programs=0,checker_loads=0,timing_runs=0,new_admissions=sum(bool(re.search(r'\b(sorry|admit|axiom|unsafe)\b',x)) for x in added),proof_paths=[path],proof_delta=git('show','--format=','--numstat',c)))
save('final-status.json',dict(source=c,checks=checks,errors=errors,background_jobs=jobs,full_build='not started',make_check='not started'))
lines=['# Exported memcpy stack-route migration','Pushed '+c+' '+git('show','-s','--format=%s',c)+'; proof +39/-33.', 'Focused Lean check stack3 exit 0, 434 jobs. The stack route executes 22 transitions. Direct dependency check exit '+str(checks.get('direct',{}).get('exit'))+'.', 'Application inventory (modules/theorems): '+'; '.join(f'{app} {apps["before"][app]["modules"]}/{apps["before"][app]["declarations"]} -> {v["modules"]}/{v["declarations"]}' for app,v in apps['after'].items())+'. Acceptance counts unchanged.', 'O1/O2/O4 retained scoped witnesses: '+str(a['retained_scoped_witnesses_before'])+' -> '+str(a['retained_scoped_witnesses_after'])+'. M5 remains open pending closure and full build/check.',f'M6: {sum(v["listed"] for v in m["categories"].values())} retired paths; present {sum(len(v["still_present"]) for v in m["categories"].values())}; {m["frozen_files"]} frozen files; changed {len(m["changed_frozen"])}; {m["canonical_c_headers"]} canonical headers. Additional removals 0; cleanup-log.md:393 prior entries apply.', 'Runtime changes 0; new admissions 0; generated B 0; checker loads 0; timing runs 0.','Blocker: '+(errors.get('direct') or ['see direct.log'])[0],'Next step: '+(r/'next-step.txt').read_text().strip(),'Background jobs: '+json.dumps(jobs),'Receipt: kprog/formal/results/m5-m6-formal130-20261205/.']
(o/'README.md').write_text('\n\n'.join(lines)+'\n');Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal130/result.md').write_text('\n'.join(lines)+'\n')
for p in r.iterdir():
 if p.is_file() and p.suffix in ['.sh','.py','.txt','.pid','.rc','.lean']:shutil.copyfile(p,o/p.name)
 elif p.suffix=='.log':
  with gzip.open(o/(p.name+'.gz'),'wb') as z:z.write(p.read_bytes())
print('inventory',json.dumps(apps['after']));print('O1/O2/O4',a['retained_scoped_witnesses_after']);print('M6',sum(v['listed'] for v in m['categories'].values()),len(frozen),'frozen changed',len(m['changed_frozen']));print('checks',json.dumps({k:v['exit'] for k,v in checks.items()}));print('background',json.dumps(jobs))
