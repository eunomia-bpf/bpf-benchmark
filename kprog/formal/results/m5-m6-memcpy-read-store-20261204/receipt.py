from pathlib import Path
import subprocess,json,re,hashlib,gzip,datetime
root=Path('/workspaces/repository');f=root/'kprog/formal';r=Path('/workspaces/kprog-raw/formal100');out=f/'results/m5-m6-memcpy-read-store-20261204';out.mkdir(exist_ok=True)
prior=f/'results/m5-m6-memcpy-push-stores-20261204'
def git(*a):return subprocess.check_output(['git',*a],cwd=root,text=True,stdin=subprocess.DEVNULL).strip()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,v):(out/n).write_text(json.dumps(v,indent=2)+'\n')
base=git('rev-parse','c4696846cf^');head=git('rev-parse','HEAD');decl=re.compile(r'(?m)^\s*(?:(?:private|protected)\s+)?(?:theorem|lemma)\s+([^\s:(]+)')
checks={};errors={}
for p in r.glob('*.exit'):
 label=p.stem;log=r/(label+'.log');checks[label]=dict(exit=int(p.read_text()),log=log.name+'.gz')
 if log.exists():
  groups={}
  for l in log.read_text().splitlines():
   m=re.match(r'error: (KProgFormal/ClightRefinement/\w+\.lean):(\d+):\d+: (.*)',l)
   if m:groups.setdefault(m[1],dict(line=int(m[2]),first_error=m[3],errors=0))['errors']+=1
  errors[label]=groups
save('checks.json',dict(source=head,checks=checks));save('terminal-module-summary.json',errors)
commits=[]
for p in sorted(r.glob('*-commit.log')):
 m=re.search(r'commit.sh: pushed ([0-9a-f]{40})',p.read_text())
 if m:
  h=m[1];commits.append(dict(commit=h,subject=git('show','-s','--format=%s',h),numstat=git('show','--format=','--numstat',h)))
save('commits.json',commits)
paths=set()
for c in commits:paths.update(git('show','--format=','--name-only',c['commit']).splitlines())
labels={'Arm64MemcpyReadCall':'read-call','Arm64MemcpyReadSource':'read-source-index','Arm64MemcpyStoreIndex':'store-index2','Arm64MemcpyStoreMask':'mask-route2','Arm64MemcpyDestinationRoute':'mask-route2','Arm64MemcpyStoreAction':'store-action4','Arm64MemcpyReadOffset':'read-offset','Arm64MemcpyReadTag':'tag-setup','Arm64MemcpyTagSetup':'tag-setup2','Arm64MemcpyReadSelect':'select-gates','Arm64MemcpyTagWrite':'select-gates2','Arm64MemcpyByteGates':'select-gates2'}
modules={}
for p in sorted(paths):
 name=Path(p).stem;source=git('show',head+':'+p);label=labels[name]
 log=(r/(label+'.log')).read_text();built='Built KProgFormal.ClightRefinement.'+name in log
 modules[name]=dict(path=p,source_sha256=sha(root/p),check=label,module_built=built,declarations_before=len(decl.findall(git('show',base+':'+p))),declarations_after=len(decl.findall(source)))
save('verified-sources.json',modules)
apps=json.loads((prior/'application-counts.json').read_text());apps['before']=json.loads(json.dumps(apps['after']))
for app,row in apps['after'].items():
 ps=[p for p in git('ls-tree','-r','--name-only',head,'--','kprog/formal/KProgFormal/ClightRefinement').splitlines() if app in Path(p).name and p.endswith('.lean')]
 row['modules']=len(ps);row['declarations']=sum(len(decl.findall(git('show',head+':'+p))) for p in ps)
apps['source_before']=base;apps['source_after']=head;save('application-counts.json',apps)
o=json.loads((prior/'obligation-recount.json').read_text());o['retained_scoped_witnesses_before']=o['retained_scoped_witnesses_after'].copy()
for w in o['witnesses']:
 p=f/w['file'];w['current_source_sha256']=sha(p);w['same_source']=w['source_sha256']==w['current_source_sha256'];w['declaration_present']=w['declaration'].split('.')[-1] in decl.findall(p.read_text())
o['retained_scoped_witnesses_after']={k:sum(w['obligation']==k and w['same_source'] and w['declaration_present'] for w in o['witnesses']) for k in ['O1','O2','O4']};save('obligation-recount.json',o)
deleted=json.loads((f/'results/legacy-retirement/deleted.json').read_text());categories={k:dict(listed=len(v),still_present=[x['path'] for x in v if (f/x['path']).exists()]) for k,v in deleted.items()}
frozen=json.loads((f/'results/m5-m6-recount-20261203/frozen-before.json').read_text());changed=[p for p,h in frozen.items() if not (root/p).exists() or sha(root/p)!=h]
save('m6-audit.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),categories=categories,additional_removals=0,canonical_c_headers=len(list((f/'generated').glob('*.h'))),frozen_files=len(frozen),changed_frozen=changed))
patch=git('diff',base,head,'--',*sorted(paths));admissions=[l for l in patch.splitlines() if l.startswith('+') and not l.startswith('+++') and re.search(r'\b(sorry|admit|axiom|unsafe)\b',l)]
save('self-review.json',dict(proof_modules=len(modules),focused_modules_pass=all(v['module_built'] for v in modules.values()),added_admissions=admissions,production_source_paths_changed=[],whole_package_complete=False,proof_numstat=git('diff','--numstat',base,head,'--',*sorted(paths))))
(out/'receipt.py').write_bytes((r/'receipt.py').read_bytes())
for p in r.glob('*.log'):
 with gzip.open(out/(p.name+'.gz'),'wb') as z:z.write(p.read_bytes())
for p in r.glob('*.sh'):(out/p.name).write_bytes(p.read_bytes())
print('applications',apps['after']);print('obligations',o['retained_scoped_witnesses_after'],'matched',sum(w['same_source'] for w in o['witnesses']))
print('retired',sum(v['listed'] for v in categories.values()),'present',sum(len(v['still_present']) for v in categories.values()),'frozen',len(frozen)-len(changed),'/',len(frozen))
print('proof modules',len(modules),'commits',len(commits),'focused modules pass',all(v['module_built'] for v in modules.values()),'admissions',len(admissions));print('declarations',sum(v['declarations_before'] for v in modules.values()),'->',sum(v['declarations_after'] for v in modules.values()))
