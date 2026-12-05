from pathlib import Path
import subprocess,json,re,hashlib,gzip,datetime
root=Path('/workspaces/repository');formal=root/'kprog/formal';raw=Path('/workspaces/kprog-raw/formal123');out=formal/'results/m5-m6-formal123-20261205';out.mkdir(exist_ok=True)
prior=formal/'results/m5-m6-selector-closure-20261205'
def git(*a):return subprocess.check_output(['git',*a],cwd=root,stdin=subprocess.DEVNULL,text=True).strip()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,v):(out/n).write_text(json.dumps(v,indent=2)+'\n')
commits=[git('rev-parse',h) for h in (raw/'commits.txt').read_text().split()];head=git('rev-parse','HEAD');base=git('rev-parse','cd2065e1b1')
rx=re.compile(r'(?m)^\s*(?:(?:private|protected)\s+)?(?:theorem|lemma)\s+([^\s:(]+)')
paths=sorted(set(p for h in commits for p in git('show','--format=','--name-only',h).splitlines() if p.endswith('.lean')))
save('commits.json',[dict(commit=h,subject=git('show','-s','--format=%s',h),numstat=git('show','--format=','--numstat',h)) for h in commits])
apps=json.loads((prior/'application-counts.json').read_text());apps['before']=json.loads(json.dumps(apps['after']))
tracked=git('ls-tree','-r','--name-only',head,'--','kprog/formal/KProgFormal/ClightRefinement').splitlines()
for app,row in apps['after'].items():
 ps=[root/p for p in tracked if app in Path(p).name and p.endswith('.lean')];row.update(modules=len(ps),declarations=sum(len(rx.findall(p.read_text())) for p in ps))
apps.update(source_before=base,source_after=head);save('application-counts.json',apps)
o=json.loads((prior/'obligation-recount.json').read_text());o['retained_scoped_witnesses_before']=o['retained_scoped_witnesses_after'].copy()
for w in o['witnesses']:
 p=formal/w['file'];w.update(current_source_sha256=sha(p),same_source=w['source_sha256']==sha(p),declaration_present=w['declaration'].split('.')[-1] in rx.findall(p.read_text()))
o['retained_scoped_witnesses_after']={k:sum(w['obligation']==k and w['same_source'] and w['declaration_present'] for w in o['witnesses']) for k in ['O1','O2','O4']};save('obligation-recount.json',o)
retired=json.loads((formal/'results/legacy-retirement/deleted.json').read_text());cats={k:dict(listed=len(v),still_present=[x['path'] for x in v if (formal/x['path']).exists()]) for k,v in retired.items()};frozen=json.loads((formal/'results/m5-m6-recount-20261203/frozen-before.json').read_text());changed=[p for p,h in frozen.items() if not (root/p).exists() or sha(root/p)!=h]
save('m6-audit.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),categories=cats,additional_removals=0,canonical_c_headers=len(list((formal/'generated').glob('*.h'))),frozen_files=len(frozen),changed_frozen=changed,cleanup_log='kprog/docs/cleanup-log.md:393; existing retirement entries apply'))
checks={p.stem:dict(exit=int(p.read_text().strip()),log=str(p.with_suffix('.log'))) for p in raw.glob('*.rc')};save('checks.json',checks)
save('snapshot.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),running_logs_are_snapshots=True,canonical_logs=str(raw)))
save('self-review.json',dict(production_changes=0,generated_programs=0,checker_loads=0,timing_runs=0,proof_paths=paths,proof_delta=git('diff','--numstat',base,head,'--',*paths),new_admissions=git('diff','--unified=0',base,head,'--',*paths).count('+sorry'),unrelated_dirty_preserved='kprog/formal/results/m5-cilium-caller-export/packaging.json'))
for p in raw.glob('*.log'):
 with gzip.open(out/(p.name+'.gz'),'wb') as f:f.write(p.read_bytes())
for n in ['receipt.py','dependents.json','closure.sh','closure2.sh','closure3.sh','closure4.sh','closure4.sh','full.sh','background.json','declaration-audit.json','restoration.json','declaration-delta.json']:
 p=raw/n
 if p.exists():(out/n).write_bytes(p.read_bytes())
print('proof commits',len(commits),'Cilium',apps['before']['Cilium'],'=>',apps['after']['Cilium']);print('O1/O2/O4',o['retained_scoped_witnesses_after'],'retired',sum(len(v) for v in retired.values()),'remaining',sum(len(v['still_present']) for v in cats.values()),'frozen',len(frozen),'changed',len(changed))
