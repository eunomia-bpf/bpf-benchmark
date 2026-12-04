from pathlib import Path
import subprocess,json,re,hashlib,gzip,datetime
root=Path('/workspaces/repository');f=root/'kprog/formal';r=Path('/workspaces/kprog-raw/formal91');out=f/'results/m5-m6-exported-store-sites-20261204';out.mkdir(exist_ok=True)
base=(r/'base.txt').read_text().strip()
def git(*a):return subprocess.check_output(['git',*a],cwd=root,text=True).strip()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,v):(out/n).write_text(json.dumps(v,indent=2)+'\n')
decl=re.compile(r'(?m)^\s*(?:(?:private|protected)\s+)?(?:theorem|lemma)\s+([^\s:(]+)')
names=['Arm64CiliumCallerMOVReturnCache','Arm64CiliumCallerReturnMaterialize','Arm64MemsetByteWrite','Arm64MemsetTagWrite','Arm64MemsetByteLane','Arm64CiliumCallerMOVStoreTag','Arm64CiliumCallerStoreTag']
labels=['arm-fix','arm-fix','memset-final','tag-fix','memset-downstream','store-tags','store-tags']
checks={}
for p in r.glob('*.json'):
 try:v=json.loads(p.read_text())
 except json.JSONDecodeError:continue
 if isinstance(v,dict) and 'command' in v and 'exit' in v:checks[p.stem]=v
save('checks.json',checks)
for p in r.glob('*.log'):
 with gzip.open(out/(p.name+'.gz'),'wb') as z:z.write(p.read_bytes())
for name in ['push-slot-composition-draft.lean','memset-tag-source-draft.lean']:
 with gzip.open(out/(name+'.gz'),'wb') as z:z.write((r/name).read_bytes())
modules={}
for n,label in zip(names,labels):
 path='kprog/formal/KProgFormal/ClightRefinement/'+n+'.lean';p=root/path;old=git('show',base+':'+path)
 built=any('Built KProgFormal.ClightRefinement.'+n+' ' in l for l in (r/(label+'.log')).read_text().splitlines())
 modules[n]=dict(path=path,source_sha256=sha(p),check=label,build_pass=built,declarations_before=len(decl.findall(old)),declarations_after=len(decl.findall(p.read_text())))
save('verified-sources.json',modules)
apps={}
for app in ['Cilium','BCC','Katran','OTel','Tetragon','Tracee']:
 ps=list((f/'KProgFormal/ClightRefinement').glob('*'+app+'*.lean'));apps[app]=dict(modules=len(ps),declarations=sum(len(decl.findall(p.read_text())) for p in ps))
prior=f/'results/m5-m6-tail-stores-20261204'
save('application-counts.json',dict(before=json.loads((prior/'application-counts.json').read_text())['after'],after=apps,basis='Application-named proof inventory; no program generation, load or timing run.'))
o=json.loads((prior/'obligation-recount.json').read_text())
for w in o['witnesses']:
 p=f/w['file'];w['current_source_sha256']=sha(p);w['same_source']=w['source_sha256']==w['current_source_sha256'];w['declaration_present']=w['declaration'].split('.')[-1] in decl.findall(p.read_text())
o['retained_scoped_witnesses_after']={k:sum(w['obligation']==k and w['same_source'] and w['declaration_present'] for w in o['witnesses']) for k in ['O1','O2','O4']};save('obligation-recount.json',o)
deleted=json.loads((f/'results/legacy-retirement/deleted.json').read_text());categories={k:dict(listed=len(v),still_present=[x['path'] for x in v if (f/x['path']).exists()]) for k,v in deleted.items()}
frozen=json.loads((f/'results/m5-m6-recount-20261203/frozen-before.json').read_text());changed=[p for p,h in frozen.items() if not (root/p).exists() or sha(root/p)!=h]
save('m6-audit.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),categories=categories,additional_removals=0,canonical_c_headers=len(list((f/'generated').glob('*.h'))),frozen_files=len(frozen),changed_frozen=changed))
paths=[v['path'] for v in modules.values()];commits=[]
for l in git('log','--reverse','--format=%H\t%s',base+'..HEAD','--',*paths).splitlines():
 h,title=l.split('\t',1);commits.append(dict(commit=h,subject=title,numstat=git('show','--format=','--numstat',h)))
save('commits.json',commits)
errors={}
for label in ['lake-current','lake-final','lake-last','lake-close']:
 groups={}
 for l in (r/(label+'.log')).read_text().splitlines():
  m=re.search(r'error: .*ClightRefinement/(\w+)\.lean:(\d+):\d+: (.*)',l)
  if m:groups.setdefault(m[1],dict(line=int(m[2]),first_error=m[3],errors=0))['errors']+=1
 errors[label]=groups
save('terminal-module-summary.json',errors)
patch=git('diff',base,'--',*paths);save('self-review.json',dict(proof_modules=len(names),focused_checks_pass=all(v['build_pass'] for v in modules.values()),added_admissions=[l for l in patch.splitlines() if l.startswith('+') and not l.startswith('+++') and re.search(r'\b(sorry|admit|axiom|unsafe)\b',l)],production_source_paths_changed=[],whole_package_complete=False))
next_step='Complete X86ProducerPushExit.from_cache by composing the pointer-slot loops and the original pointer and tag stores, then thread the changed heap, access equality and nextblock through X86ProducerPushDeallocate and X86ProducerPushReturn. The saved push-slot-composition-draft.lean is unverified: its five branch evaluations compile, but tail_skip_pointer_slots fails during simplification of the composed path. Migrate Arm64MemsetTagSource from the saved noncomputable draft (remaining goals at lines 121 and 157), then migrate Arm64CiliumCallerMOVMemoryWriterGuard:47 and Arm64CiliumCallerMemoryWriterGuard:46 using lake-close.log. Provide cargo on PATH for make check, whose check_lookup_ambiguity.py currently exits before lake build. Continue the dependency scan until lake build and make check pass.'
text='# formal91 result\n\n'+'\n'.join(c['commit']+' '+c['subject'] for c in commits)+'\n\n'
text+=f"Proof modules checked and pushed: {len(modules)}; production delta 0; added admissions 0.\nChanged-module declarations {sum(v['declarations_before'] for v in modules.values())} -> {sum(v['declarations_after'] for v in modules.values())}.\n"
text+='Application proof inventory before -> after (modules/declarations): '+ '; '.join(a+' '+str(v['modules'])+'/'+str(v['declarations'])+' -> '+str(apps[a]['modules'])+'/'+str(apps[a]['declarations']) for a,v in json.loads((out/'application-counts.json').read_text())['before'].items())+'.\n'
text+='O1/O2/O4 scoped witnesses 4/1/1 -> '+ '/'.join(str(o['retained_scoped_witnesses_after'][k]) for k in ['O1','O2','O4'])+'; source hashes matching '+str(sum(w['same_source'] for w in o['witnesses']))+'/6; new complete obligations 0/0/0.\n'
text+=f"M6 retired paths absent {sum(v['listed']-len(v['still_present']) for v in categories.values())}; frozen hashes matching {len(frozen)-len(changed)}/{len(frozen)}; canonical C headers 140; additional removals 0.\n"
for label in ['lake-close','make-close']:
 c=checks[label];text+=f"{label}: exit {c['exit']}, {c['seconds']} s.\n"
text+='Remaining full-build modules: '+', '.join(errors['lake-close'])+'.\n'
text+='Blocker: make check cannot start its lookup-ambiguity check because cargo is absent from PATH. M5/M6 package closure remains open.\nNext: '+next_step+'\n'
text+='Start files: kprog/formal/KProgFormal/ClightRefinement/{X86ProducerPushExitSource,X86ProducerPushExit,X86ProducerPushDeallocate,X86ProducerPushReturn,Arm64MemsetTagSource,Arm64CiliumCallerMOVMemoryWriterGuard,Arm64CiliumCallerMemoryWriterGuard}.lean.\n'
text+='Raw logs and unverified drafts: /workspaces/kprog-raw/formal91. All jobs finished; no pending PIDs. Unrelated dirty packaging.json preserved.\n'
(out/'result.md').write_text(text);(Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal91')/'result.md').write_text(text)
for n in ['receipt.py','monitor.py']:(out/n).write_bytes((r/n).read_bytes())
print(json.dumps(dict(receipt=str(out.relative_to(root)),modules=len(modules),focused_pass=all(v['build_pass'] for v in modules.values()),commits=len(commits),counts=apps,scoped=o['retained_scoped_witnesses_after'],frozen_changed=len(changed))))
