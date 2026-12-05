from pathlib import Path
import subprocess,json,re,hashlib,gzip,datetime
root=Path('/workspaces/repository');f=root/'kprog/formal';raw=Path('/workspaces/kprog-raw/formal106');out=f/'results/m5-m6-register-sentinel-20261205';out.mkdir(exist_ok=True)
prior=f/'results/m5-m6-follow-through-20261205'
def git(*args):return subprocess.check_output(['git',*args],cwd=root,text=True,stdin=subprocess.DEVNULL).strip()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,v):(out/n).write_text(json.dumps(v,indent=2)+'\n')
base=(raw/'base.txt').read_text().strip();head=git('rev-parse','HEAD');decl=re.compile(r'(?m)^\s*(?:(?:private|protected)\s+)?(?:theorem|lemma)\s+([^\s:(]+)')
commits=(raw/'commits.txt').read_text().splitlines() if (raw/'commits.txt').exists() else []
paths=sorted(set(p for h in commits for p in git('show','--format=','--name-only',h).splitlines()))
save('commits.json',[dict(commit=h,subject=git('show','-s','--format=%s',h),numstat=git('show','--format=','--numstat',h)) for h in commits])
modules={}
for path in paths:
 p=root/path;n=p.stem;rc=raw/(('register' if n=='Arm64RegisterReads' else n)+'.rc');modules[n]=dict(path=path,source_sha256=sha(p),check_exit=int(rc.read_text()) if rc.exists() else None,check_evidence=str(raw/(('register' if n=='Arm64RegisterReads' else n)+'.log')),declarations_before=len(decl.findall(git('show',base+':'+path))),declarations_after=len(decl.findall(p.read_text())))
save('verified-sources.json',modules)
checks={};errors={}
for d in [Path('/workspaces/kprog-raw/formal105'),raw]:
 for p in d.glob('*.log'):
  if '-commit' in p.stem:continue
  if d.name=='formal105' and p.stem not in ['full-close','check-close']:continue
  if not (p.stem in ['full-close','check-close'] or p.stem.startswith(('X86Producer','Arm64Memcpy','Arm64ReadNone','Arm64Mov','register','after-','full','check'))):continue
  rc=p.with_suffix('.rc');key=d.name+'-'+p.stem;checks[key]=dict(exit=int(rc.read_text()) if rc.exists() else None,raw_log=str(p));groups={}
  for line in p.read_text(errors='replace').splitlines():
   m=re.search(r'(KProgFormal/ClightRefinement/\w+\.lean):(\d+):\d+: error: (.*)',line) or re.search(r'error: (KProgFormal/ClightRefinement/\w+\.lean):(\d+):\d+: (.*)',line)
   if m:groups.setdefault(m[1],dict(line=int(m[2]),first_error=m[3],errors=0))['errors']+=1
  errors[key]=groups
  with gzip.open(out/(key+'.log.gz'),'wb') as z:z.write(p.read_bytes())
save('checks.json',dict(source_before=base,source_after=head,checks=checks));save('terminal-module-summary.json',errors)
apps=json.loads((prior/'application-counts.json').read_text());apps['before']=json.loads(json.dumps(apps['after']))
tracked=git('ls-tree','-r','--name-only',head,'--','kprog/formal/KProgFormal/ClightRefinement').splitlines()
for app,row in apps['after'].items():
 ps=[root/p for p in tracked if app in Path(p).name and p.endswith('.lean')];row['modules']=len(ps);row['declarations']=sum(len(decl.findall(p.read_text())) for p in ps)
apps['source_before']=base;apps['source_after']=head;save('application-counts.json',apps)
o=json.loads((prior/'obligation-recount.json').read_text());o['retained_scoped_witnesses_before']=o['retained_scoped_witnesses_after'].copy()
for w in o['witnesses']:
 p=f/w['file'];w['current_source_sha256']=sha(p);w['same_source']=w['source_sha256']==w['current_source_sha256'];w['declaration_present']=w['declaration'].split('.')[-1] in decl.findall(p.read_text())
o['retained_scoped_witnesses_after']={k:sum(w['obligation']==k and w['same_source'] and w['declaration_present'] for w in o['witnesses']) for k in ['O1','O2','O4']};save('obligation-recount.json',o)
deleted=json.loads((f/'results/legacy-retirement/deleted.json').read_text());categories={k:dict(listed=len(v),still_present=[x['path'] for x in v if (f/x['path']).exists()]) for k,v in deleted.items()}
frozen=json.loads((f/'results/m5-m6-recount-20261203/frozen-before.json').read_text());changed=[p for p,h in frozen.items() if not (root/p).exists() or sha(root/p)!=h]
save('m6-audit.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),categories=categories,additional_removals=0,canonical_c_headers=len(list((f/'generated').glob('*.h'))),frozen_files=len(frozen),changed_frozen=changed))
patch=git('diff',base,head,'--',*paths) if paths else '';admissions=[l for l in patch.splitlines() if l.startswith('+') and not l.startswith('+++') and re.search(r'\b(sorry|admit|axiom|unsafe)\b',l)]
save('self-review.json',dict(proof_modules=len(modules),focused_modules_pass=bool(modules) and all(v['check_exit']==0 for v in modules.values()),added_admissions=admissions,production_source_paths_changed=[],whole_package_complete=False,proof_numstat=git('diff','--numstat',base,head,'--',*paths) if paths else ''))
for p in raw.glob('*.sh'):(out/p.name).write_bytes(p.read_bytes())
(out/'receipt.py').write_bytes((raw/'receipt.py').read_bytes())
print('proof modules',len(modules),'declarations',sum(v['declarations_before'] for v in modules.values()),'->',sum(v['declarations_after'] for v in modules.values()),'admissions',len(admissions));print('applications',apps['after']);print('O1/O2/O4',o['retained_scoped_witnesses_after'],'source hashes',sum(w['same_source'] for w in o['witnesses']),'/',len(o['witnesses']));print('retired absent',sum(v['listed']-len(v['still_present']) for v in categories.values()),'frozen matching',len(frozen)-len(changed),'/',len(frozen));print('check statuses',{k:v['exit'] for k,v in checks.items()})
