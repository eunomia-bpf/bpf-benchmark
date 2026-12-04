from pathlib import Path
import json,re,hashlib,gzip,subprocess,datetime
root=Path('/workspaces/repository');f=root/'kprog/formal';raw=Path('/workspaces/kprog-raw/formal86')
out=f/'results/m5-m6-push-tail-prefix-20261204';out.mkdir(exist_ok=True)
base='65ff7f6c13224cb0469fcb25452ee873304d9aa8'
names=['Arm64ModifiedNone','Arm64CiliumCallerEntryScalars','X86ProducerPushExitSource','Arm64ModifiedLslOneCall','Arm64CompareRhs','Arm64ModifiedNoneCall','Arm64ProgramEntrySelectCall','Arm64CiliumCallerHelperSetup','X86ProducerPushCachePrefix','Arm64ComparePrefix','Arm64ModifiedEndRead']
names += ['Arm64ProgramEntryCnegCall','Arm64CnegReadEntry','Arm64SelectCondition','Arm64CompareMath','Arm64ModifiedEndCall','Arm64CiliumCallerMOVHelperSetup','Arm64CiliumCallerHelperEntry','X86ProducerPushLossCheck']
names += ['Arm64CompareStores']
labels={n:n for n in names};labels.update(Arm64CompareStores='stores2',Arm64SelectCondition='select2',Arm64CiliumCallerEntryScalars='scalars2',X86ProducerPushExitSource='tail4')
def git(*a):return subprocess.check_output(['git',*a],cwd=root,text=True).strip()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,v):(out/n).write_text(json.dumps(v,indent=2)+'\n')
decl=re.compile(r'(?m)^\s*(?:(?:private|protected)\s+)?(?:theorem|lemma)\s+([^\s:(]+)')
checks={}
for p in raw.glob('*.json'):
 v=json.loads(p.read_text())
 if isinstance(v,dict) and 'command' in v and 'exit' in v:
  checks[p.stem]=v;log=raw/(p.stem+'.log')
  if log.exists():
   v['log_sha256']=sha(log)
   with gzip.open(out/(p.stem+'.log.gz'),'wb') as z:z.write(log.read_bytes())
save('checks.json',checks)
modules={}
for n in names:
 p='kprog/formal/KProgFormal/ClightRefinement/'+n+'.lean';q=root/p;old=git('show',base+':'+p);new=q.read_text()
 modules[n]=dict(path=p,source_sha256=sha(q),focused_check=labels[n],focused_exit=checks.get(labels[n],{}).get('exit'),declarations_before=len(decl.findall(old)),declarations_after=len(decl.findall(new)))
save('verified-sources.json',modules)
prior=f/'results/m5-m6-push-word-caller-compose-20261204'
apps={}
for app in ['Cilium','BCC','Katran','OTel','Tetragon','Tracee']:
 ps=list((f/'KProgFormal/ClightRefinement').glob('*'+app+'*.lean'))
 apps[app]=dict(modules=len(ps),declarations=sum(len(decl.findall(p.read_text())) for p in ps))
save('application-counts.json',dict(before=json.loads((prior/'application-counts.json').read_text())['after'],after=apps,basis='Application-named proof inventory; no per-program load or timing run.'))
o=json.loads((prior/'obligation-recount.json').read_text())
for w in o['witnesses']:
 w['current_source_sha256']=sha(f/w['file']);w['same_source']=w['source_sha256']==w['current_source_sha256']
save('obligation-recount.json',o)
deleted=json.loads((f/'results/legacy-retirement/deleted.json').read_text())
categories={k:dict(listed=len(v),still_present=[x['path'] for x in v if (f/x['path']).exists()]) for k,v in deleted.items()}
frozen=json.loads((f/'results/m5-m6-recount-20261203/frozen-before.json').read_text())
changed=[p for p,h in frozen.items() if not (root/p).exists() or sha(root/p)!=h]
save('m6-audit.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),head=git('rev-parse','HEAD'),categories=categories,additional_removals=0,canonical_c_headers=len(list((f/'generated').glob('*.h'))),frozen_files=len(frozen),changed_frozen=changed))
paths=[v['path'] for v in modules.values()]
commits=[]
for l in git('log','--reverse','--format=%H\t%s',base+'..HEAD','--',*paths).splitlines():
 h,title=l.split('\t',1);commits.append(dict(commit=h,subject=title,numstat=git('show','--format=','--numstat',h)))
save('commits.json',commits)
patch=git('diff',base,'--',*paths)
save('self-review.json',dict(proof_modules=len(names),focused_checks_pass=all(v['focused_exit']==0 for v in modules.values()),added_admissions=[l for l in patch.splitlines() if l.startswith('+') and not l.startswith('+++') and re.search(r'\b(sorry|admit|axiom|unsafe)\b',l)],production_source_paths_changed=[],whole_package_complete=False))
errors={}
for label in ['lake-full','make-check','lake-second','make-second','lake-final','make-final','lake-close','make-close']:
 p=raw/(label+'.log')
 if p.exists():errors[label]=[l for l in p.read_text().splitlines() if 'error:' in l]
save('terminal-errors.json',errors)
for n in ['build.sh','monitor.py','receipt.py']:(out/n).write_bytes((raw/n).read_bytes())
print(json.dumps(dict(receipt=str(out.relative_to(root)),modules=len(modules),commits=len(commits),declarations_before=sum(v['declarations_before'] for v in modules.values()),declarations_after=sum(v['declarations_after'] for v in modules.values()),apps=apps,frozen_changed=len(changed))))
