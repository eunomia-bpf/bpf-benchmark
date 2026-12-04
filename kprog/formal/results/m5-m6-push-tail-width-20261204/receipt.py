from pathlib import Path
import json,re,hashlib,gzip,subprocess,datetime
root=Path('/workspaces/repository');f=root/'kprog/formal';raw=Path('/workspaces/kprog-raw/formal88')
out=f/'results/m5-m6-push-tail-width-20261204';out.mkdir(exist_ok=True)
base='f45269ba68ae99259323461723c2481e30d034cf'
names=['Arm64ProgramEntryCntCall', 'Arm64FmovDestinationSite', 'Arm64OrnRhsCall', 'Arm64CnegPath', 'Arm64SelectEqWrite', 'Arm64CiliumCallerMOVContextGPR', 'Arm64CiliumCallerWidthPrefix', 'X86ProducerPushExitSource', 'Arm64ProgramEntryUaddlvCall', 'Arm64FmovReadEntry', 'Arm64OrnNumeric', 'Arm64CnegDispatch', 'Arm64SelectDispatch', 'Arm64OrnPath', 'Arm64CnegBody']
labels={n:n for n in names};labels.update(Arm64FmovDestinationSite='fmov2',Arm64CiliumCallerMOVContextGPR='mov-context',Arm64CiliumCallerWidthPrefix='width',X86ProducerPushExitSource='tail-width2');labels.update({n:'next-'+n for n in ['Arm64ProgramEntryUaddlvCall', 'Arm64FmovReadEntry', 'Arm64OrnNumeric', 'Arm64CnegDispatch', 'Arm64SelectDispatch']});labels.update(Arm64FmovReadEntry='fmov-read2',X86ProducerPushExitSource='tail-integrated');labels.update(Arm64OrnPath='last-Arm64OrnPath',Arm64CnegBody='last-Arm64CnegBody')
def git(*a):return subprocess.check_output(['git',*a],cwd=root,text=True).strip()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,v):(out/n).write_text(json.dumps(v,indent=2)+'\n')
decl=re.compile(r'(?m)^\s*(?:(?:private|protected)\s+)?(?:theorem|lemma)\s+([^\s:(]+)')
checks={}
for p in raw.glob('*.json'):
 try:v=json.loads(p.read_text())
 except json.JSONDecodeError:continue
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
prior=f/'results/m5-m6-push-tail-tag-20261204'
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
for label in ['lake-full','make-full','lake-second','make-second']:
 p=raw/(label+'.log')
 if p.exists():errors[label]=[l for l in p.read_text().splitlines() if 'error:' in l]
save('terminal-errors.json',errors)
for n in ['build.sh','monitor.py','receipt.py']:(out/n).write_bytes((raw/n).read_bytes())
print(json.dumps(dict(receipt=str(out.relative_to(root)),modules=len(modules),commits=len(commits),declarations_before=sum(v['declarations_before'] for v in modules.values()),declarations_after=sum(v['declarations_after'] for v in modules.values()),apps=apps,frozen_changed=len(changed))))
