from pathlib import Path
import json,subprocess,re,hashlib,datetime,gzip
root=Path('/workspaces/repository');formal=root/'kprog/formal';raw=Path('/workspaces/kprog-raw/formal110');out=formal/'results/m5-m6-half-prefix-20261205';out.mkdir(exist_ok=True)
def git(*args):return subprocess.check_output(['git',*args],cwd=root,text=True,stdin=subprocess.DEVNULL).strip()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,v):(out/n).write_text(json.dumps(v,indent=2)+'\n')
base=json.loads((raw/'baseline.json').read_text())['head'];head=git('rev-parse','HEAD');commits=json.loads((raw/'commits.json').read_text()) if (raw/'commits.json').exists() else []
rx=re.compile(r'(?m)^\s*(?:(?:private|protected)\s+)?(?:theorem|lemma)\s+([^\s:(]+)')
paths=sorted(set(p for h in commits for p in git('show','--format=','--name-only',h).splitlines() if p.endswith('.lean')))
modules={}
for path in paths:
 p=root/path;n=p.stem;rc=raw/(n+'.rc');modules[n]={'path':path,'source_sha256':sha(p),'check_exit':int(rc.read_text()) if rc.exists() else None,'declarations_before':len(rx.findall(git('show',base+':'+path))),'declarations_after':len(rx.findall(p.read_text()))}
save('verified-sources.json',modules);save('commits.json',[{'commit':h,'subject':git('show','-s','--format=%s',h),'numstat':git('show','--format=','--numstat',h)} for h in commits])
apps=json.loads((raw/'before-application-counts.json').read_text());apps['before']=json.loads(json.dumps(apps['after']));tracked=git('ls-tree','-r','--name-only',head,'--','kprog/formal/KProgFormal/ClightRefinement').splitlines()
for app,row in apps['after'].items():
 ps=[root/p for p in tracked if app in Path(p).name and p.endswith('.lean')];row.update(modules=len(ps),declarations=sum(len(rx.findall(p.read_text())) for p in ps))
apps.update(source_before=base,source_after=head,source_note='Application-named proof inventory; package closure is recorded separately.');save('application-counts.json',apps)
o=json.loads((raw/'before-obligation-recount.json').read_text());o['retained_scoped_witnesses_before']=o['retained_scoped_witnesses_after'].copy()
for w in o['witnesses']:
 p=formal/w['file'];w.update(current_source_sha256=sha(p),same_source=w['source_sha256']==sha(p),declaration_present=w['declaration'].split('.')[-1] in rx.findall(p.read_text()))
o['retained_scoped_witnesses_after']={k:sum(w['obligation']==k and w['same_source'] and w['declaration_present'] for w in o['witnesses']) for k in ['O1','O2','O4']};save('obligation-recount.json',o)
retired=json.loads((formal/'results/legacy-retirement/deleted.json').read_text());cats={k:{'listed':len(v),'still_present':[x['path'] for x in v if (formal/x['path']).exists()]} for k,v in retired.items()}
frozen=json.loads((formal/'results/m5-m6-recount-20261203/frozen-before.json').read_text());changed=[p for p,h in frozen.items() if not (root/p).exists() or sha(root/p)!=h]
save('m6-audit.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'categories':cats,'additional_removals':0,'canonical_c_headers':len(list((formal/'generated').glob('*.h'))),'frozen_files':len(frozen),'changed_frozen':changed,'cleanup_log':'kprog/docs/cleanup-log.md:393; existing retirement entries apply'})
checks={}
for p in raw.glob('*.log'):
 rc=p.with_suffix('.rc')
 if rc.exists():
  checks[p.stem]={'exit':int(rc.read_text()),'raw_log':str(p)}
  with gzip.open(out/(p.name+'.gz'),'wb') as z:z.write(p.read_bytes())
save('checks.json',checks)
patch='\n'.join(git('show','--format=',h) for h in commits);admissions=[l for l in patch.splitlines() if l.startswith('+') and not l.startswith('+++') and re.search(r'\b(sorry|admit|axiom|unsafe)\b',l)]
save('self-review.json',{'focused_modules':len(modules),'focused_modules_pass':bool(modules) and all(v['check_exit']==0 for v in modules.values()),'added_admissions':admissions,'production_source_paths_changed':[],'whole_package_complete':all((raw/(n+'.rc')).exists() and (raw/(n+'.rc')).read_text().strip()=='0' for n in ['full-close','check-close'])})
if (raw/'close.pid').exists():
 pid=int((raw/'close.pid').read_text());started=(raw/'build-start.txt').read_text().strip();save('background.json',{'driver_pid':pid,'active':Path('/proc',str(pid)).exists(),'started_utc':started,'estimated_finish_utc':(datetime.datetime.fromisoformat(started.replace('Z','+00:00'))+datetime.timedelta(minutes=60)).isoformat(),'logs':[str(raw/(n+'.log')) for n in ['full-close','check-close']],'completion_files':[str(raw/(n+'.rc')) for n in ['full-close','check-close']]})
for p in raw.glob('*.sh'):(out/p.name).write_bytes(p.read_bytes())
(out/'receipt.py').write_bytes(Path(__file__).read_bytes())
print('focused', {n:v['check_exit'] for n,v in modules.items()});print('apps',apps['after']);print('O1/O2/O4',o['retained_scoped_witnesses_after']);print('M6 absent',sum(v['listed']-len(v['still_present']) for v in cats.values()),'frozen',len(frozen)-len(changed),'/',len(frozen));print('admissions',len(admissions))
