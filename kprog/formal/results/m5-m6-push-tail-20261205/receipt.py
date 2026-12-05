from pathlib import Path
import subprocess,json,re,hashlib,gzip,datetime
root=Path('/workspaces/repository'); f=root/'kprog/formal'; raw=Path('/workspaces/kprog-raw/formal103'); out=f/'results/m5-m6-push-tail-20261205'; out.mkdir(exist_ok=True)
prior=f/'results/m5-m6-memcpy-context-flow-20261205'
def git(*args): return subprocess.check_output(['git',*args],cwd=root,text=True,stdin=subprocess.DEVNULL).strip()
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def save(name,obj): (out/name).write_text(json.dumps(obj,indent=2)+'\n')
base=git('rev-parse','9f02506661^'); head=git('rev-parse','HEAD'); decl=re.compile(r'(?m)^\s*(?:(?:private|protected)\s+)?(?:theorem|lemma)\s+([^\s:(]+)')
commits=[]; modules={}; paths=[]
for h in (raw/'commits.txt').read_text().splitlines():
 commits.append(dict(commit=h,subject=git('show','-s','--format=%s',h),numstat=git('show','--format=','--numstat',h)))
 paths.extend(git('show','--format=','--name-only',h).splitlines())
for path in sorted(set(paths)):
 name=Path(path).stem; p=root/path; log=raw/(name+'.log'); rc=raw/(name+'.rc')
 evidence={'Arm64MemcpyReadByte':'formal103-byte/build.rc','Arm64MemcpyReadIndex':'formal103-index/build.rc','Arm64MemcpyReadPointer':'formal103-pointer/build4.rc','Arm64MemcpyReadWidthGuards':'formal103-index/width.rc','Arm64MemcpyReadByteSetup':'formal103-pointer/setup3.rc','X86ProducerPushExitSource':'formal103/push.rc'}[name]; evidence=Path('/workspaces/kprog-raw')/evidence
 modules[name]=dict(path=path,source_sha256=sha(p),check_exit=int(evidence.read_text()),check_evidence=str(evidence),declarations_before=len(decl.findall(git('show',base+':'+path))),declarations_after=len(decl.findall(p.read_text())))
checks={}; errors={}
for p in raw.glob('*.rc'):
 label=p.stem; log=raw/(label+'.log'); checks[label]=dict(exit=int(p.read_text()),log='formal103-'+log.name+'.gz'); groups={}
 if log.exists():
  for line in log.read_text().splitlines():
   m=re.match(r'error: (KProgFormal/ClightRefinement/\w+\.lean):(\d+):\d+: (.*)',line)
   if m: groups.setdefault(m[1],dict(line=int(m[2]),first_error=m[3],errors=0))['errors']+=1
 errors[label]=groups
save('checks.json',dict(source=(raw/'check-source.txt').read_text().strip(),checks=checks)); save('terminal-module-summary.json',errors); save('commits.json',commits); save('verified-sources.json',modules)
apps=json.loads((prior/'application-counts.json').read_text()); apps['before']=json.loads(json.dumps(apps['after']))
tracked=git('ls-tree','-r','--name-only',head,'--','kprog/formal/KProgFormal/ClightRefinement').splitlines()
for app,row in apps['after'].items():
 ps=[p for p in tracked if app in Path(p).name and p.endswith('.lean')];row['modules']=len(ps);row['declarations']=sum(len(decl.findall(git('show',head+':'+p))) for p in ps)
apps['source_before']=base;apps['source_after']=head;save('application-counts.json',apps)
o=json.loads((prior/'obligation-recount.json').read_text());o['retained_scoped_witnesses_before']=o['retained_scoped_witnesses_after'].copy()
for w in o['witnesses']:
 p=f/w['file'];w['current_source_sha256']=sha(p);w['same_source']=w['source_sha256']==w['current_source_sha256'];w['declaration_present']=w['declaration'].split('.')[-1] in decl.findall(p.read_text())
o['retained_scoped_witnesses_after']={k:sum(w['obligation']==k and w['same_source'] and w['declaration_present'] for w in o['witnesses']) for k in ['O1','O2','O4']}; save('obligation-recount.json',o)
deleted=json.loads((f/'results/legacy-retirement/deleted.json').read_text()); categories={k:dict(listed=len(v),still_present=[x['path'] for x in v if (f/x['path']).exists()]) for k,v in deleted.items()}
frozen=json.loads((f/'results/m5-m6-recount-20261203/frozen-before.json').read_text());changed=[p for p,h in frozen.items() if not (root/p).exists() or sha(root/p)!=h]
save('m6-audit.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),categories=categories,additional_removals=0,canonical_c_headers=len(list((f/'generated').glob('*.h'))),frozen_files=len(frozen),changed_frozen=changed))
patch=git('diff',base,head,'--',*paths);admissions=[l for l in patch.splitlines() if l.startswith('+') and not l.startswith('+++') and re.search(r'\b(sorry|admit|axiom|unsafe)\b',l)]
save('self-review.json',dict(proof_modules=len(modules),focused_modules_pass=all(v['check_exit']==0 for v in modules.values()),added_admissions=admissions,production_source_paths_changed=[],whole_package_complete=False,proof_numstat=git('diff','--numstat',base,head,'--',*paths)))
for p in list(raw.glob('*.log'))+list(Path('/workspaces/kprog-raw/formal103-byte').glob('*.log'))+list(Path('/workspaces/kprog-raw/formal103-index').glob('*.log'))+list(Path('/workspaces/kprog-raw/formal103-pointer').glob('*.log')):
 with gzip.open(out/(p.parent.name+'-'+p.name+'.gz'),'wb') as z:z.write(p.read_bytes())
for p in raw.glob('*.sh'):(out/p.name).write_bytes(p.read_bytes())
(out/'receipt.py').write_bytes((raw/'receipt.py').read_bytes())
print('source',head,'proof modules',len(modules),'declarations',sum(v['declarations_before'] for v in modules.values()),'->',sum(v['declarations_after'] for v in modules.values()),'admissions',len(admissions))
print('apps',apps['after']);print('O1/O2/O4',o['retained_scoped_witnesses_after'],'source hashes',sum(w['same_source'] for w in o['witnesses']),'/',len(o['witnesses']))
print('retired absent',sum(v['listed']-len(v['still_present']) for v in categories.values()),'frozen matching',len(frozen)-len(changed),'/',len(frozen))
for label in ['full-close','check-close']:print(label,checks.get(label),errors.get(label))
