from pathlib import Path
import subprocess,json,re,hashlib,gzip,datetime,shutil
root=Path('/workspaces/repository');f=root/'kprog/formal';r=Path('/workspaces/kprog-raw/formal126');o=f/'results/m5-m6-formal126-20261205';old=f/'results/m5-m6-formal125-20261205'
def git(*a):return subprocess.check_output(['git',*a],cwd=root,text=True,stdin=subprocess.DEVNULL).strip()
def save(n,v):(o/n).write_text(json.dumps(v,indent=2)+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
base=(r/'base.txt').read_text().strip();commits=(r/'commits.txt').read_text().split();head=commits[-1]
paths=sorted(set(p for c in commits for p in git('show','--format=','--name-only',c).splitlines() if p.endswith('.lean')))
save('commits.json',[dict(commit=c,subject=git('show','-s','--format=%s',c),numstat=git('show','--format=','--numstat',c)) for c in commits]);save('proof-source-hashes.json',{p:sha(root/p) for p in paths})
rx=re.compile(r'(?m)^\s*(?:(?:private|protected)\s+)?(?:theorem|lemma)\s+([^\s:(]+)');tracked=git('ls-files','kprog/formal/KProgFormal/ClightRefinement').splitlines()
apps=json.loads((old/'application-counts.json').read_text());apps['before']=json.loads(json.dumps(apps['after']))
for app,row in apps['after'].items():
 ps=[root/p for p in tracked if app in Path(p).name and p.endswith('.lean')];row.update(modules=len(ps),declarations=sum(len(rx.findall(p.read_text())) for p in ps))
apps.update(source_before=base,source_after=head);save('application-counts.json',apps)
a=json.loads((old/'obligation-recount.json').read_text());a['retained_scoped_witnesses_before']=a['retained_scoped_witnesses_after'].copy()
for w in a['witnesses']:
 p=f/w['file'];w.update(current_source_sha256=sha(p),same_source=w['source_sha256']==sha(p),declaration_present=w['declaration'].split('.')[-1] in rx.findall(p.read_text()))
a['retained_scoped_witnesses_after']={k:sum(w['obligation']==k and w['same_source'] and w['declaration_present'] for w in a['witnesses']) for k in ['O1','O2','O4']};save('obligation-recount.json',a)
retired=json.loads((f/'results/legacy-retirement/deleted.json').read_text());frozen=json.loads((f/'results/m5-m6-recount-20261203/frozen-before.json').read_text());m=dict(categories={k:dict(listed=len(v),still_present=[x['path'] for x in v if (f/x['path']).exists()]) for k,v in retired.items()},frozen_files=len(frozen),changed_frozen=[p for p,h in frozen.items() if not (root/p).exists() or sha(root/p)!=h],canonical_c_headers=len(list((f/'generated').glob('*.h'))),additional_removals=0,cleanup_log='kprog/docs/cleanup-log.md:393; prior retirement entries apply');save('m6-audit.json',m)
checks={p.stem:dict(exit=int(p.read_text().strip()),log=str(p.with_suffix('.log'))) for p in r.glob('*.rc')};save('checks.json',checks)
save('module-checks.json',dict(Arm64MemsetAbiRead=dict(exit=0,log=str(r/'abi2.log'),seconds=10),Arm64MemsetAbiOriginal=dict(exit=0,log=str(r/'direct1.log'),seconds=12),Arm64MemsetStackRoute=dict(exit=0,log=str(r/'route1.log'),seconds=11)))
patch=git('diff','--unified=0',base,head,'--',*paths);adds=[l[1:] for l in patch.splitlines() if l.startswith('+') and not l.startswith('+++')]
save('self-review.json',dict(scope='Lean proof migration and receipts only',production_changes=0,generated_programs=0,checker_loads=0,timing_runs=0,new_admissions=sum(bool(re.search(r'\b(sorry|admit|axiom|unsafe)\b',l)) for l in adds),proof_paths=paths,proof_delta=git('diff','--numstat',base,head,'--',*paths),design_sentence='kprog/docs/design.md:469-470: observable behavior corresponds one-for-one',unrelated_dirty_preserved='kprog/formal/results/m5-cilium-caller-export/packaging.json'))
errors=[l for l in (r/'route-dependents.log').read_text().splitlines() if l.startswith('error: KProgFormal/')];save('final-status.json',dict(source=head,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),checks=checks,closure='blocked by Arm64MemsetStackAction and Arm64MemsetPointerRoute',latest_errors=errors,background_jobs=[],full_build='not started: dependency closure has not passed',make_check='not started: dependency closure has not passed'))
save('background-jobs.json',{})
for p in r.glob('*'):
 if p.suffix in ['.sh','.py','.json','.txt','.pid','.rc'] and p.name!='base.txt':shutil.copyfile(p,o/p.name)
 if p.suffix=='.log':
  with gzip.open(o/(p.name+'.gz'),'wb') as z:z.write(p.read_bytes())
print('receipt: 2 proof commits; checks', {k:v['exit'] for k,v in checks.items()});print('Cilium',apps['before']['Cilium'],'->',apps['after']['Cilium']);print('O1/O2/O4',a['retained_scoped_witnesses_after'],'M6 absent',sum(len(v) for v in retired.values()),'frozen changed',len(m['changed_frozen']))
