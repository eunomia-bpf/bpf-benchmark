from pathlib import Path
import subprocess,json,re,hashlib,gzip,datetime
root=Path('/workspaces/repository');f=root/'kprog/formal';raw=Path('/workspaces/kprog-raw/formal109');out=f/'results/m5-m6-exported-successors-20261205';out.mkdir(exist_ok=True)
prior=f/'results/m5-m6-closure-bindings-20261205'
def git(*a):return subprocess.check_output(['git',*a],cwd=root,text=True,stdin=subprocess.DEVNULL).strip()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,o):(out/n).write_text(json.dumps(o,indent=2)+'\n')
commits=json.loads((raw/'commits.json').read_text());base=git('rev-parse',commits[0]+'^');head=git('rev-parse','HEAD')
decl=re.compile(r'(?m)^\s*(?:(?:private|protected)\s+)?(?:theorem|lemma)\s+([^\s:(]+)')
paths=sorted(set(p for h in commits for p in git('show','--format=','--name-only',h).splitlines()))
save('commits.json',[dict(commit=h,subject=git('show','-s','--format=%s',h),numstat=git('show','--format=','--numstat',h)) for h in commits])
modules={}
for path in paths:
 p=root/path;n=p.stem;tag=next((n+x for x in ['-bound','-final',''] if (raw/(n+x+'.rc')).exists()))
 modules[n]=dict(path=path,source_sha256=sha(p),check_exit=int((raw/(tag+'.rc')).read_text()),check_evidence=str(raw/(tag+'.log')),declarations_before=len(decl.findall(git('show',base+':'+path))),declarations_after=len(decl.findall(p.read_text())))
save('verified-sources.json',modules)
apps=json.loads((prior/'application-counts.json').read_text());apps['before']=json.loads(json.dumps(apps['after']))
tracked=git('ls-tree','-r','--name-only',head,'--','kprog/formal/KProgFormal/ClightRefinement').splitlines()
for app,row in apps['after'].items():
 ps=[root/p for p in tracked if app in Path(p).name and p.endswith('.lean')];row.update(modules=len(ps),declarations=sum(len(decl.findall(p.read_text())) for p in ps))
apps.update(source_before=base,source_after=head,source_note='Application-named proof inventory. Focused checks concern the listed modules; full package closure is pending.');save('application-counts.json',apps)
o=json.loads((prior/'obligation-recount.json').read_text());o['retained_scoped_witnesses_before']=o['retained_scoped_witnesses_after'].copy()
for w in o['witnesses']:
 p=f/w['file'];w.update(current_source_sha256=sha(p),same_source=w['source_sha256']==sha(p),declaration_present=w['declaration'].split('.')[-1] in decl.findall(p.read_text()))
o['retained_scoped_witnesses_after']={k:sum(w['obligation']==k and w['same_source'] and w['declaration_present'] for w in o['witnesses']) for k in ['O1','O2','O4']};save('obligation-recount.json',o)
deleted=json.loads((f/'results/legacy-retirement/deleted.json').read_text());categories={k:dict(listed=len(v),still_present=[x['path'] for x in v if (f/x['path']).exists()]) for k,v in deleted.items()}
frozen=json.loads((f/'results/m5-m6-recount-20261203/frozen-before.json').read_text());changed=[p for p,h in frozen.items() if not (root/p).exists() or sha(root/p)!=h]
now=datetime.datetime.now(datetime.timezone.utc)
save('m6-audit.json',dict(utc=now.isoformat(),categories=categories,additional_removals=0,canonical_c_headers=len(list((f/'generated').glob('*.h'))),frozen_files=len(frozen),changed_frozen=changed,cleanup_log='kprog/docs/cleanup-log.md:393; existing retirement entries apply'))
patch='\n'.join(git('show','--format=',h) for h in commits);admissions=[l for l in patch.splitlines() if l.startswith('+') and not l.startswith('+++') and re.search(r'\b(sorry|admit|axiom|unsafe)\b',l)]
save('self-review.json',dict(focused_modules=len(modules),focused_modules_pass=all(x['check_exit']==0 for x in modules.values()),added_admissions=admissions,production_source_paths_changed=[],whole_package_complete=False))
checks={}
for d,tags in [(Path('/workspaces/kprog-raw/formal108'),['full-close','check-close']),(raw,[p.stem for p in raw.glob('*.log')])]:
 for tag in tags:
  p=d/(tag+'.log');rc=d/(tag+'.rc')
  if not p.exists():continue
  key=d.name+'-'+tag;checks[key]=dict(exit=int(rc.read_text()) if rc.exists() else None,raw_log=str(p))
  if rc.exists():
   with gzip.open(out/(key+'.log.gz'),'wb') as z:z.write(p.read_bytes())
save('checks.json',dict(snapshot_utc=now.isoformat(),source_before=base,source_after=head,checks=checks))
if (raw/'close.pid').exists():
 pid=int((raw/'close.pid').read_text());start=(raw/'build-start.txt').read_text().strip();estimate=(datetime.datetime.fromisoformat(start.replace('Z','+00:00'))+datetime.timedelta(minutes=60)).isoformat()
 save('background.json',dict(driver_pid=pid,active=Path('/proc',str(pid)).exists(),started_utc=start,estimated_finish_utc=estimate,estimate_note='Estimate; inspect completion files for actual finish.',logs=[str(raw/(s+'.log')) for s in ['full-close','check-close']],completion_files=[str(raw/(s+'.rc')) for s in ['full-close','check-close']]))
for p in raw.glob('*.sh'):(out/p.name).write_bytes(p.read_bytes())
(out/'receipt.py').write_bytes(Path(__file__).read_bytes())
print('Modules', {n:v['check_exit'] for n,v in modules.items()})
print('Declarations',sum(v['declarations_before'] for v in modules.values()),'->',sum(v['declarations_after'] for v in modules.values()))
print('Applications',apps['after']);print('O1/O2/O4',o['retained_scoped_witnesses_after'],'new',o['new_complete_obligations'])
print('M6 absent',sum(v['listed']-len(v['still_present']) for v in categories.values()),'frozen',len(frozen)-len(changed),'/',len(frozen))
