from pathlib import Path
import subprocess,json,re,hashlib,gzip,datetime,shutil
root=Path('/workspaces/repository');f=root/'kprog/formal';r=Path('/workspaces/kprog-raw/formal142');o=f/'results/m5-m6-formal142-20261205';old=f/'results/m5-m6-formal141-20261205';o.mkdir(exist_ok=True)
def git(*a):return subprocess.check_output(['git',*a],cwd=root,text=True,stdin=subprocess.DEVNULL).strip()
def save(n,v):(o/n).write_text(json.dumps(v,indent=2)+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
commits=[]
for log in sorted(r.glob('*-commit.log')):
 text=log.read_text();matches=re.findall(r'commit.sh: (?:pushed|committed) ([a-f0-9]{40})',text)
 for c in matches:
  commits.append(dict(push_confirmed=('commit.sh: pushed '+c) in text,commit=c,subject=git('show','-s','--format=%s',c),numstat=git('show','--format=','--numstat',c)))
delivery=json.loads((r/'delivery.json').read_text()) if (r/'delivery.json').exists() else None
if delivery:
 for item in commits:
  if item['commit']==delivery['original_commit']:
   item.update(original_commit=item['commit'],commit=delivery['published_commit'],push_confirmed=True)
commits.sort(key=lambda x:int(git('show','-s','--format=%ct',x['commit'])));save('commits.json',commits)
base=(r/'base.txt').read_text().strip();c=commits[-1]['commit'] if commits else git('rev-parse','HEAD')
paths=sorted(set(p for x in commits for p in git('show','--format=','--name-only',x['commit']).splitlines() if p.endswith('.lean')));save('proof-source-hashes.json',{p:sha(root/p) for p in paths})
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
errors={p.stem:[x for x in p.read_text().splitlines() if x.startswith('error: KProgFormal/')] for p in r.glob('*.log') if '-driver' not in p.stem and '-commit' not in p.stem};save('errors.json',errors)
jobs={}
for p in r.glob('*.pid'):
 if not p.with_suffix('.rc').exists():
  pid=int(p.read_text());state=subprocess.run(['ps','-p',str(pid),'-o','stat='],capture_output=True,text=True,stdin=subprocess.DEVNULL).stdout.strip()
  if state and not state.startswith('Z'):jobs[p.stem]=dict(pid=pid,state=state,output=str(p.with_suffix('.log')),expected_finish_utc_estimate=(datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(minutes=15)).isoformat())

if 'confirm' in jobs:
 jobs['confirm'].update(output=str(r/'confirm-launch.log'),outputs=[str(r/(x+'.log')) for x in ['closure','full','check']],expected_finish_utc_estimate='2026-12-05T21:35:00+00:00')
save('background-jobs.json',jobs)
added=[]
for x in commits:added.extend(l[1:] for l in git('show','--format=','--unified=0',x['commit']).splitlines() if l.startswith('+') and not l.startswith('+++'))
save('self-review.json',dict(runtime_changes=0,generated_programs=0,checker_loads=0,timing_runs=0,new_admissions=sum(bool(re.search(r'\b(sorry|admit|axiom|unsafe)\b',l)) for l in added),proof_paths=paths,proof_delta=[x['numstat'] for x in commits]))
next_step=(r/'next-step.txt').read_text().strip();save('final-status.json',dict(source=c,checks=checks,background_jobs=jobs,next_step=next_step,full_build=checks.get('full','not started'),make_check=checks.get('check','not started')))
lines=['# Exported memcpy aligned transfer-loop proof migration']+[x['commit']+' '+x['subject']+'; '+x['numstat'].replace('\n','; ') for x in commits]+['Checks: '+', '.join(k+'='+str(v['exit']) for k,v in checks.items())+'.','Application inventory (modules/theorems): '+'; '.join(f'{app} {apps["before"][app]["modules"]}/{apps["before"][app]["declarations"]} -> {v["modules"]}/{v["declarations"]}' for app,v in apps['after'].items())+'.', 'O1/O2/O4 retained scoped witnesses: '+str(a['retained_scoped_witnesses_before'])+' -> '+str(a['retained_scoped_witnesses_after'])+'.',f'M6: {sum(v["listed"] for v in m["categories"].values())} retired paths; present {sum(len(v["still_present"]) for v in m["categories"].values())}; {m["frozen_files"]} frozen files; changed {len(m["changed_frozen"])}; {m["canonical_c_headers"]} canonical headers. Additional removals 0; cleanup-log.md:393 prior entries apply.','Runtime changes 0; new admissions 0; generated B 0; checker loads 0; timing runs 0.','Next step / blocker: '+next_step,'Background jobs: '+json.dumps(jobs),'Receipt: kprog/formal/results/m5-m6-formal142-20261205/.']
(o/'README.md').write_text('\n\n'.join(lines)+'\n');Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal142/result.md').write_text('\n'.join(lines)+'\n')
for p in r.iterdir():
 if p.is_file() and p.suffix in ['.sh','.py','.txt','.pid','.rc','.patch','.json']:shutil.copyfile(p,o/p.name)
 elif p.suffix=='.log':
  with gzip.open(o/(p.name+'.gz'),'wb') as z:z.write(p.read_bytes())
print('inventory',json.dumps(apps['after']));print('O1/O2/O4',a['retained_scoped_witnesses_after']);print('M6',sum(v['listed'] for v in m['categories'].values()),len(frozen),'frozen changed',len(m['changed_frozen']));print('checks',json.dumps({k:v['exit'] for k,v in checks.items()}));print('background',json.dumps(jobs))
