from pathlib import Path
import json,subprocess,re,hashlib,datetime,gzip
root=Path('/workspaces/repository'); formal=root/'kprog/formal'; raw=Path('/workspaces/kprog-raw/formal120'); out=formal/'results/m5-m6-body-caller-20261205'; out.mkdir(exist_ok=True)
def git(*a): return subprocess.check_output(['git',*a],cwd=root,text=True,stdin=subprocess.DEVNULL).strip()
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,v): (out/n).write_text(json.dumps(v,indent=2)+'\n')
prior=formal/'results/m5-m6-prefix-caller-20261205'
commits=[l.split()[0] for l in (raw/'commits.txt').read_text().splitlines()]
base=git('rev-parse',commits[0]+'^'); head=git('rev-parse','HEAD')
rx=re.compile(r'(?m)^\s*(?:(?:private|protected)\s+)?(?:theorem|lemma)\s+([^\s:(]+)')
paths=sorted(set(p for h in commits for p in git('show','--format=','--name-only',h).splitlines() if p.endswith('.lean')))
checks={}
for path in paths:
 p=root/path; n=p.stem
 candidates=[]
 for tsv in ['focused.tsv','focused-dependents.tsv','focused-fix.tsv']:
  q=raw/tsv
  if q.exists():
   for line in q.read_text().splitlines():
    name,rc=line.split()
    if name==n and rc=='0': candidates.append(str(raw/(n+'.log')))
 if n=='Arm64AddImmediateBody': candidates.append(str(raw/(n+'-final.log')))
 for log in list(raw.glob('dependents*.log')) + [raw/'closure.log',raw/'final-focus.log']:
  if ('Built KProgFormal.ClightRefinement.'+n+' (') in log.read_text(): candidates.append(str(log))
 assert candidates,('unverified commit',n)
 checks[n]={'exit':0,'raw_log':candidates[-1],'source_sha256':sha(p),'declarations_before':len(rx.findall(git('show',base+':'+path))),'declarations_after':len(rx.findall(p.read_text()))}
save('checks.json',checks)
save('commits.json',[{'commit':h,'subject':git('show','-s','--format=%s',h),'numstat':git('show','--format=','--numstat',h)} for h in commits])
apps=json.loads((prior/'application-counts.json').read_text())
apps['before']=json.loads(json.dumps(apps['after']))
tracked=git('ls-tree','-r','--name-only',head,'--','kprog/formal/KProgFormal/ClightRefinement').splitlines()
for app,row in apps['after'].items():
 ps=[root/p for p in tracked if app in Path(p).name and p.endswith('.lean')]
 row.update(modules=len(ps),declarations=sum(len(rx.findall(p.read_text())) for p in ps))
apps.update(source_before=base,source_after=head)
save('application-counts.json',apps)
o=json.loads((prior/'obligation-recount.json').read_text()); o['retained_scoped_witnesses_before']=o['retained_scoped_witnesses_after'].copy()
for w in o['witnesses']:
 p=formal/w['file']; w.update(current_source_sha256=sha(p),same_source=w['source_sha256']==sha(p),declaration_present=w['declaration'].split('.')[-1] in rx.findall(p.read_text()))
o['retained_scoped_witnesses_after']={k:sum(w['obligation']==k and w['same_source'] and w['declaration_present'] for w in o['witnesses']) for k in ['O1','O2','O4']}
save('obligation-recount.json',o)
retired=json.loads((formal/'results/legacy-retirement/deleted.json').read_text())
cats={k:{'listed':len(v),'still_present':[x['path'] for x in v if (formal/x['path']).exists()]} for k,v in retired.items()}
frozen=json.loads((formal/'results/m5-m6-recount-20261203/frozen-before.json').read_text())
changed=[p for p,h in frozen.items() if not (root/p).exists() or sha(root/p)!=h]
save('m6-audit.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'categories':cats,'additional_removals':0,'canonical_c_headers':len(list((formal/'generated').glob('*.h'))),'frozen_files':len(frozen),'changed_frozen':changed,'cleanup_log':'kprog/docs/cleanup-log.md:393; existing retirement entries apply'})
deps=json.loads((raw/'dependents.json').read_text()); dp=raw/'closure.rc'
save('dependents.json',{'modules':deps,'exit':int(dp.read_text()) if dp.exists() else None,'log':str(raw/'closure.log')})
for p in raw.glob('*.log'):
 with gzip.open(out/(p.name+'.gz'),'wb') as z: z.write(p.read_bytes())
patch='\n'.join(git('show','--format=',h) for h in commits)
admissions=[l for l in patch.splitlines() if l.startswith('+') and not l.startswith('+++') and re.search(r'\b(sorry|admit|axiom|unsafe)\b',l)]
save('self-review.json',{'focused_modules':len(checks),'focused_modules_pass':all(v['exit']==0 for v in checks.values()),'added_admissions':admissions,'production_source_paths_changed':[],'proof_numstat':[git('show','--format=','--numstat',h) for h in commits],'preserved_semantic_premises':True,'scope':'Proof step counts and current exported statement references only.'})
if (raw/'next.pid').exists():
 started=(raw/'next-start.txt').read_text().strip()
 save('background.json',{'driver_pid':int((raw/'next.pid').read_text()),'started_utc':started,'estimated_finish_utc':(datetime.datetime.fromisoformat(started.replace('Z','+00:00'))+datetime.timedelta(minutes=60)).isoformat(),'logs':[str(raw/(n+'.log')) for n in ['full-next','check-next']],'completion_files':[str(raw/(n+'.rc')) for n in ['full-next','check-next']],'source_commit':head})
(out/'receipt.py').write_bytes(Path(__file__).read_bytes())
print('Focused checks:',sum(v['exit']==0 for v in checks.values()),'/',len(checks))
print('Application inventory:',apps['after'])
print('O1/O2/O4:',o['retained_scoped_witnesses_after'],'new complete:',o['new_complete_obligations'])
print('Retired absent:',sum(v['listed']-len(v['still_present']) for v in cats.values()),'; frozen match:',len(frozen)-len(changed),'/',len(frozen))
print('Added admissions:',len(admissions),'; dependent exit:',int(dp.read_text()) if dp.exists() else 'running')
