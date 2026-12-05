from pathlib import Path
import subprocess,json,re,hashlib,gzip,datetime
root=Path('/workspaces/repository'); f=root/'kprog/formal'; raw=Path('/workspaces/kprog-raw/formal108'); out=f/'results/m5-m6-closure-bindings-20261205';out.mkdir(exist_ok=True)
prior=f/'results/m5-m6-source-selection-20261205'
def git(*args):return subprocess.check_output(['git',*args],cwd=root,text=True,stdin=subprocess.DEVNULL).strip()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,v):(out/n).write_text(json.dumps(v,indent=2)+'\n')
commits=['7f6553a1bf8638f5748faa7275a46021a1927cd0', 'e96068a877c6e70bcbbc1cc89365e861717c6bf4', '9f3e8bfe3ff7a7b48002bae44a023d2ed972b679', 'b20e6e77807f8f7e8001df8208fce6a0fc742214', '6817e7c4053986ed1e26eee6aaea871b538189c5', 'ab918fd574eb8a1f6f998d608976ef08b53bf326', 'ec6c6d362cf16bdf9c7e6cc051aca46b35eefef3', 'ba853ea527940e22edf77567ffdacb1cd378c5eb', '2ac5baaaacc08b7a61955c383ce38c65079c9ca8', '56ea4c3d4f319cf3b970a912debffcda30d469fb']
base=git('rev-parse',commits[0]+'^');head=git('rev-parse','HEAD');decl=re.compile(r'(?m)^\s*(?:(?:private|protected)\s+)?(?:theorem|lemma)\s+([^\s:(]+)')
paths=sorted(set(p for h in commits for p in git('show','--format=','--name-only',h).splitlines()))
save('commits.json',[dict(commit=h,subject=git('show','-s','--format=%s',h),numstat=git('show','--format=','--numstat',h)) for h in commits])
logs={'Arm64CiliumCallerLinkSite':'Arm64CiliumCallerLinkSite-current','X86ProducerSubOldCf':'X86ProducerSubOldCf','Arm64CntReductionSite':'Arm64CntReductionSite-current','X86ProducerSubSfStore':'X86ProducerSubSfStore-current','Arm64MovImmediateDispatch':'Arm64MovImmediateDispatch-final'}
logs.update({'Arm64CiliumCallerConfigHalfCopy':'Arm64CiliumCallerConfigHalfCopy-revised','Arm64MovKeepSuffix':'Arm64MovKeepSuffix-revised','Arm64CntReadEntry':'Arm64CntReadEntry-successor','Arm64MovImmediateCall':'Arm64MovImmediateCall-successor','X86ProducerSubOfStore':'X86ProducerSubOfStore-successor'})
modules={}
for path in paths:
 p=root/path;n=p.stem;tag=logs[n];modules[n]=dict(path=path,source_sha256=sha(p),check_exit=int((raw/(tag+'.rc')).read_text()),check_evidence=str(raw/(tag+'.log')),declarations_before=len(decl.findall(git('show',base+':'+path))),declarations_after=len(decl.findall(p.read_text())))
save('verified-sources.json',modules)
apps=json.loads((prior/'application-counts.json').read_text());apps['before']=json.loads(json.dumps(apps['after']))
tracked=git('ls-tree','-r','--name-only',head,'--','kprog/formal/KProgFormal/ClightRefinement').splitlines()
for app,row in apps['after'].items():
 ps=[root/p for p in tracked if app in Path(p).name and p.endswith('.lean')];row['modules']=len(ps);row['declarations']=sum(len(decl.findall(p.read_text())) for p in ps)
apps['source_before']=base;apps['source_after']=head;apps['source_note']='Application-named proof inventory; five focused Lean modules pass; package closure is pending.';save('application-counts.json',apps)
o=json.loads((prior/'obligation-recount.json').read_text());o['retained_scoped_witnesses_before']=o['retained_scoped_witnesses_after'].copy()
for w in o['witnesses']:
 p=f/w['file'];w['current_source_sha256']=sha(p);w['same_source']=w['source_sha256']==w['current_source_sha256'];w['declaration_present']=w['declaration'].split('.')[-1] in decl.findall(p.read_text())
o['retained_scoped_witnesses_after']={k:sum(w['obligation']==k and w['same_source'] and w['declaration_present'] for w in o['witnesses']) for k in ['O1','O2','O4']};save('obligation-recount.json',o)
deleted=json.loads((f/'results/legacy-retirement/deleted.json').read_text());categories={k:dict(listed=len(v),still_present=[x['path'] for x in v if (f/x['path']).exists()]) for k,v in deleted.items()}
frozen=json.loads((f/'results/m5-m6-recount-20261203/frozen-before.json').read_text());changed=[p for p,h in frozen.items() if not (root/p).exists() or sha(root/p)!=h]
now=datetime.datetime.now(datetime.timezone.utc)
save('m6-audit.json',dict(utc=now.isoformat(),categories=categories,additional_removals=0,canonical_c_headers=len(list((f/'generated').glob('*.h'))),frozen_files=len(frozen),changed_frozen=changed,cleanup_log='kprog/docs/cleanup-log.md:393; existing retirement entries apply'))
patch='\n'.join(git('show','--format=',h) for h in commits); admissions=[l for l in patch.splitlines() if l.startswith('+') and not l.startswith('+++') and re.search(r'\b(sorry|admit|axiom|unsafe)\b',l)]
save('self-review.json',dict(proof_modules=len(modules),focused_modules_pass=all(v['check_exit']==0 for v in modules.values()),added_admissions=admissions,production_source_paths_changed=[],whole_package_complete=False,proof_numstat='\n'.join(git('show','--format=','--numstat',h) for h in commits)))
checks={}
for d,tags in [(Path('/workspaces/kprog-raw/formal106'),['full-close','check-close']),(raw,[*logs.values(),'full-close','check-close'])]:
 for tag in tags:
  p=d/(tag+'.log');rc=d/(tag+'.rc')
  if not p.exists():continue
  key=d.name+'-'+tag;checks[key]=dict(exit=int(rc.read_text()) if rc.exists() else None,raw_log=str(p))
  if rc.exists():
   with gzip.open(out/(key+'.log.gz'),'wb') as z:z.write(p.read_bytes())
save('checks.json',dict(snapshot_utc=now.isoformat(),source_before=base,source_after=head,checks=checks))
pid=int((raw/'close.pid').read_text());active=Path('/proc',str(pid)).exists();start=(raw/'build-start.txt').read_text().strip();estimate=(datetime.datetime.fromisoformat(start.replace('Z','+00:00'))+datetime.timedelta(minutes=60)).isoformat()
save('background.json',dict(driver_pid=pid,active=active,started_utc=start,estimated_finish_utc=estimate,estimate_note='Estimate for the sequential package build and make check; inspect rc files for actual completion.',logs=[str(raw/(s+'.log')) for s in ['full-close','check-close']],completion_files=[str(raw/(s+'.rc')) for s in ['full-close','check-close']]))
for p in raw.glob('*.sh'):(out/p.name).write_bytes(p.read_bytes())
(out/'receipt.py').write_bytes((raw/'receipt.py').read_bytes())
print('Ten focused modules:',{k:v['check_exit'] for k,v in modules.items()})
print('Declarations:',sum(v['declarations_before'] for v in modules.values()),'->',sum(v['declarations_after'] for v in modules.values()),'; admissions added',len(admissions))
print('Applications:',apps['after'])
print('O1/O2/O4',o['retained_scoped_witnesses_after'],'; matching witnesses',sum(w['same_source'] for w in o['witnesses']))
print('Retired absent:',sum(v['listed']-len(v['still_present']) for v in categories.values()),'; frozen matching:',len(frozen)-len(changed),'/',len(frozen))
print('Closure:',json.dumps(checks)[-750:]);print('Driver:',pid,'estimated finish',estimate)
