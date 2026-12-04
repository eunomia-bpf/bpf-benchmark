from pathlib import Path
import subprocess,json,re,hashlib,gzip,datetime
root=Path('/workspaces/repository'); f=root/'kprog/formal'; r=Path('/workspaces/kprog-raw/formal96')
out=f/'results/m5-m6-stack-base-backedge-20261204';out.mkdir(exist_ok=True)
prior=f/'results/m5-m6-memset-store-route-20261204'
base=subprocess.check_output(['git','rev-parse','097e76006ed21e10c3b76f78ca92cbb52e37eb9d^'],cwd=root,text=True).strip()
def git(*a):return subprocess.check_output(['git',*a],cwd=root,text=True).strip()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,v):(out/n).write_text(json.dumps(v,indent=2)+'\n')
decl=re.compile(r'(?m)^\s*(?:(?:private|protected)\s+)?(?:theorem|lemma)\s+([^\s:(]+)')
names=['Arm64MemsetStackBaseBackedge','X86ProducerPushExitSource','Arm64MemsetIterationResources','Arm64MemsetIterationAdvance','Arm64MemsetIterationEntry','Arm64MemsetWriteLoop','Arm64MemsetTagTransfer','Arm64MemsetTagTransferLoop'];labels=['backedge-aligned','push-source3','iteration','advance','entry','write-loop','tag-transfer2','tag-loop3'];modules={}
for n,label in zip(names,labels):
 p=Path('kprog/formal/KProgFormal/ClightRefinement')/(n+'.lean')
 modules[n]=dict(path=str(p),source_sha256=sha(root/p),check=label,exit=int((r/(label+'.exit')).read_text()),declarations_before=len(decl.findall(git('show',base+':'+str(p)))),declarations_after=len(decl.findall((root/p).read_text())))
save('verified-sources.json',modules)
apps={}
for app in ['Cilium','BCC','Katran','OTel','Tetragon','Tracee']:
 ps=list((f/'KProgFormal/ClightRefinement').glob('*'+app+'*.lean'));apps[app]=dict(modules=len(ps),declarations=sum(len(decl.findall(p.read_text())) for p in ps))
save('application-counts.json',dict(before=json.loads((prior/'application-counts.json').read_text())['after'],after=apps,basis='Application-named proof inventory; no program generation, loads or timing runs.'))
o=json.loads((prior/'obligation-recount.json').read_text());o['retained_scoped_witnesses_before']=o['retained_scoped_witnesses_after'].copy()
for w in o['witnesses']:
 p=f/w['file'];w['current_source_sha256']=sha(p);w['same_source']=w['source_sha256']==w['current_source_sha256'];w['declaration_present']=w['declaration'].split('.')[-1] in decl.findall(p.read_text())
o['retained_scoped_witnesses_after']={k:sum(w['obligation']==k and w['same_source'] and w['declaration_present'] for w in o['witnesses']) for k in ['O1','O2','O4']};save('obligation-recount.json',o)
deleted=json.loads((f/'results/legacy-retirement/deleted.json').read_text());categories={k:dict(listed=len(v),still_present=[x['path'] for x in v if (f/x['path']).exists()]) for k,v in deleted.items()}
frozen=json.loads((f/'results/m5-m6-recount-20261203/frozen-before.json').read_text());changed=[p for p,h in frozen.items() if not (root/p).exists() or sha(root/p)!=h]
save('m6-audit.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),categories=categories,additional_removals=0,canonical_c_headers=len(list((f/'generated').glob('*.h'))),frozen_files=len(frozen),changed_frozen=changed))
checks={};errors={}
for label in ['backedge-before','backedge-after','backedge-aligned','push-source','push-source2','push-source3','lake','make','lake-final','make-final','lake-end','make-end','iteration','advance','entry','write-loop','lake-next','make-next','lake-scan','make-scan','lake-close','make-close','tag-transfer','tag-transfer2','tag-loop','tag-loop2','tag-loop3','lake-transfer','make-transfer','lake-loop','make-loop']:
 p=r/(label+'.exit');log=r/(label+'.log')
 if not p.exists():continue
 checks[label]=dict(exit=int(p.read_text()),log=str(log));groups={}
 for l in log.read_text().splitlines():
  m=re.search(r'(?:error: )?(?:KProgFormal/ClightRefinement/)(\w+)\.lean:(\d+):\d+: (?:error[^:]*: )?(.*)',l)
  if m and ('error' in l):groups.setdefault(m[1],dict(line=int(m[2]),first_error=m[3],errors=0))['errors']+=1
 errors[label]=groups
save('checks.json',checks);save('terminal-module-summary.json',errors)
paths=[v['path'] for v in modules.values()];commits=[]
for l in git('log','--reverse','--format=%H\t%s',base+'..HEAD','--',*paths).splitlines():
 h,title=l.split('\t',1);commits.append(dict(commit=h,subject=title,numstat=git('show','--format=','--numstat',h)))
save('commits.json',commits)
patch=git('diff',base,'--',*paths);admissions=[l for l in patch.splitlines() if l.startswith('+') and not l.startswith('+++') and re.search(r'\b(sorry|admit|axiom|unsafe)\b',l)]
save('self-review.json',dict(proof_modules=len(names),focused_checks_pass=all(v['exit']==0 for v in modules.values()),added_admissions=admissions,production_source_paths_changed=[],whole_package_complete=False))
for p in r.glob('*.log'):
 with gzip.open(out/(p.name+'.gz'),'wb') as z:z.write(p.read_bytes())
print('applications',apps);print('obligations',o['retained_scoped_witnesses_after'],'matched',sum(w['same_source'] for w in o['witnesses']))
print('retired',sum(v['listed'] for v in categories.values()),'present',sum(len(v['still_present']) for v in categories.values()),'frozen',len(frozen)-len(changed),'/',len(frozen))
print('module_declarations',sum(v['declarations_before'] for v in modules.values()),'->',sum(v['declarations_after'] for v in modules.values()))
print('checks',{k:v['exit'] for k,v in checks.items()});print('remaining',list(errors.get('lake-loop',{})))
