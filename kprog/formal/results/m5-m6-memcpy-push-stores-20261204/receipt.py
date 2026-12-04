from pathlib import Path
import subprocess,json,re,hashlib,gzip,datetime
root=Path('/workspaces/repository');f=root/'kprog/formal';r=Path('/workspaces/kprog-raw/formal99');out=f/'results/m5-m6-memcpy-push-stores-20261204';out.mkdir(exist_ok=True)
prior=f/'results/m5-m6-release-mov-successor-20261204'
def git(*a):return subprocess.check_output(['git',*a],cwd=root,text=True,stdin=subprocess.DEVNULL).strip()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,v):(out/n).write_text(json.dumps(v,indent=2)+'\n')
base=git('rev-parse','efe016b838^');head=git('rev-parse','HEAD');decl=re.compile(r'(?m)^\s*(?:(?:private|protected)\s+)?(?:theorem|lemma)\s+([^\s:(]+)')
checks={};errors={}
for p in r.glob('*.rc'):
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
modules={}
labels={'Arm64MemcpyStackSetup':'memcpy-stack3','Arm64MemcpyDestinationTag':'destination-tag2','Arm64MemcpyArmSelect':'arm-select','Arm64MemcpyAbiRead':'abi-read3','Arm64MemcpyStackRoute':'stack-route2','X86ProducerPushExitSource':'slot-finish','Arm64MemcpyPointerRoute':'pointer-route3'}
for p in sorted(paths):
 name=Path(p).stem;source=git('show',head+':'+p);label=labels[name]
 modules[name]=dict(path=p,source_sha256=sha(root/p),check=label,exit=checks[label]['exit'],declarations_before=len(decl.findall(git('show',base+':'+p))),declarations_after=len(decl.findall(source)))
save('verified-sources.json',modules)
apps={}
for rev,label in [(base,'before'),(head,'after')]:
 rows={}
 for app in ['Cilium','BCC','Katran','OTel','Tetragon','Tracee']:
  ps=[p for p in git('ls-tree','-r','--name-only',rev,'--','kprog/formal/KProgFormal/ClightRefinement').splitlines() if app in Path(p).name and p.endswith('.lean')]
  rows[app]=dict(modules=len(ps),declarations=sum(len(decl.findall(git('show',rev+':'+p))) for p in ps))
 apps[label]=rows
save('application-counts.json',dict(**apps,basis='Application-named proof inventory on committed source; no program generation, loads or timing runs.'))
o=json.loads((prior/'obligation-recount.json').read_text());o['retained_scoped_witnesses_before']=o['retained_scoped_witnesses_after'].copy()
for w in o['witnesses']:
 p=f/w['file'];w['current_source_sha256']=sha(p);w['same_source']=w['source_sha256']==w['current_source_sha256'];w['declaration_present']=w['declaration'].split('.')[-1] in decl.findall(p.read_text())
o['retained_scoped_witnesses_after']={k:sum(w['obligation']==k and w['same_source'] and w['declaration_present'] for w in o['witnesses']) for k in ['O1','O2','O4']};save('obligation-recount.json',o)
deleted=json.loads((f/'results/legacy-retirement/deleted.json').read_text());categories={k:dict(listed=len(v),still_present=[x['path'] for x in v if (f/x['path']).exists()]) for k,v in deleted.items()}
frozen=json.loads((f/'results/m5-m6-recount-20261203/frozen-before.json').read_text());changed=[p for p,h in frozen.items() if not (root/p).exists() or sha(root/p)!=h]
save('m6-audit.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),categories=categories,additional_removals=0,canonical_c_headers=len(list((f/'generated').glob('*.h'))),frozen_files=len(frozen),changed_frozen=changed))
patch=git('diff',base,head,'--',*sorted(paths));admissions=[l for l in patch.splitlines() if l.startswith('+') and not l.startswith('+++') and re.search(r'\b(sorry|admit|axiom|unsafe)\b',l)]
save('self-review.json',dict(proof_modules=len(modules),focused_checks_pass=all(v['exit']==0 for v in modules.values()),added_admissions=admissions,production_source_paths_changed=[],whole_package_complete=False,proof_numstat=git('diff','--numstat',base,head,'--',*sorted(paths))))
(out/'receipt.py').write_bytes((r/'receipt.py').read_bytes())
for p in r.glob('*.log'):
 with gzip.open(out/(p.name+'.gz'),'wb') as z:z.write(p.read_bytes())
for p in r.glob('*.sh'):(out/p.name).write_bytes(p.read_bytes())
print('applications',apps['after']);print('obligations',o['retained_scoped_witnesses_after'],'matched',sum(w['same_source'] for w in o['witnesses']))
print('retired',sum(v['listed'] for v in categories.values()),'present',sum(len(v['still_present']) for v in categories.values()),'frozen',len(frozen)-len(changed),'/',len(frozen))
print('proof modules',len(modules),'commits',len(commits),'focused checks pass',all(v['exit']==0 for v in modules.values()),'admissions',len(admissions));print('declarations',sum(v['declarations_before'] for v in modules.values()),'->',sum(v['declarations_after'] for v in modules.values()))
