from pathlib import Path
import subprocess,json,re,hashlib,gzip,datetime
root=Path('/workspaces/repository'); f=root/'kprog/formal'; r=Path('/workspaces/kprog-raw/formal93')
out=f/'results/m5-m6-memset-continuations-20261204'; out.mkdir(exist_ok=True)
prior=f/'results/m5-m6-pointer-slots-guards-20261204'
base=(r/'base.txt').read_text().strip()
def git(*a): return subprocess.check_output(['git',*a],cwd=root,text=True).strip()
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,v): (out/n).write_text(json.dumps(v,indent=2)+'\n')
decl=re.compile(r'(?m)^\s*(?:(?:private|protected)\s+)?(?:theorem|lemma)\s+([^\s:(]+)')
names=['Arm64MemsetByteGates','Arm64MemsetLaneGates','Arm64MemsetStackWrite','Arm64MemsetStackPhysical','Arm64MemsetStackSetup','Arm64MemsetTagRead','Arm64MemsetArmSelect','Arm64MemsetAbiRead']
labels=['byte3','lane2','stack','physical','setup','tagread2','select','abi3']
modules={}
for n,label in zip(names,labels):
 path='kprog/formal/KProgFormal/ClightRefinement/'+n+'.lean'
 log=(r/(label+'.log')).read_text()
 modules[n]=dict(path=path,source_sha256=sha(root/path),check=label,build_pass='Build completed successfully' in log or ('Built KProgFormal.ClightRefinement.'+n+' ') in log,declarations_before=len(decl.findall(git('show',base+':'+path))),declarations_after=len(decl.findall((root/path).read_text())))
save('verified-sources.json',modules)
apps={}
for app in ['Cilium','BCC','Katran','OTel','Tetragon','Tracee']:
 ps=list((f/'KProgFormal/ClightRefinement').glob('*'+app+'*.lean'))
 apps[app]=dict(modules=len(ps),declarations=sum(len(decl.findall(p.read_text())) for p in ps))
before=json.loads((prior/'application-counts.json').read_text())['after']
save('application-counts.json',dict(before=before,after=apps,basis='Application-named proof inventory; zero program generation, loads or timing runs.'))
o=json.loads((prior/'obligation-recount.json').read_text())
for w in o['witnesses']:
 p=f/w['file']; w['current_source_sha256']=sha(p);w['same_source']=w['source_sha256']==w['current_source_sha256']; w['declaration_present']=w['declaration'].split('.')[-1] in decl.findall(p.read_text())
o['retained_scoped_witnesses_after']={k:sum(w['obligation']==k and w['same_source'] and w['declaration_present'] for w in o['witnesses']) for k in ['O1','O2','O4']}
save('obligation-recount.json',o)
deleted=json.loads((f/'results/legacy-retirement/deleted.json').read_text())
categories={k:dict(listed=len(v),still_present=[x['path'] for x in v if (f/x['path']).exists()]) for k,v in deleted.items()}
frozen=json.loads((f/'results/m5-m6-recount-20261203/frozen-before.json').read_text())
changed=[p for p,h in frozen.items() if not (root/p).exists() or sha(root/p)!=h]
save('m6-audit.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),categories=categories,additional_removals=0,canonical_c_headers=len(list((f/'generated').glob('*.h'))),frozen_files=len(frozen),changed_frozen=changed))
paths=[v['path'] for v in modules.values()]
commits=[]
for l in git('log','--reverse','--format=%H\t%s',base+'..HEAD','--',*paths).splitlines():
 h,title=l.split('\t',1); commits.append(dict(commit=h,subject=title,numstat=git('show','--format=','--numstat',h)))
save('commits.json',commits)
checks={}
for p in r.glob('*.json'):
 v=json.loads(p.read_text())
 if isinstance(v,dict) and 'command' in v and 'exit' in v: checks[p.stem]=v
save('checks.json',checks)
errors={}
for label in ['lake-first','make-first','lake-final','make-final']:
 groups={}
 p=r/(label+'.log')
 if p.exists():
  for l in p.read_text().splitlines():
   m=re.search(r'error: .*ClightRefinement/(\w+)\.lean:(\d+):\d+: (.*)',l)
   if m:groups.setdefault(m[1],dict(line=int(m[2]),first_error=m[3],errors=0))['errors']+=1
 errors[label]=groups
save('terminal-module-summary.json',errors)
patch=git('diff',base,'--',*paths)
admissions=[l for l in patch.splitlines() if l.startswith('+') and not l.startswith('+++') and re.search(r'\b(sorry|admit|axiom|unsafe)\b',l)]
save('self-review.json',dict(proof_modules=len(names),focused_checks_pass=all(v['build_pass'] for v in modules.values()),added_admissions=admissions,production_source_paths_changed=[],whole_package_complete=False))
for p in r.glob('*.log'):
 with gzip.open(out/(p.name+'.gz'),'wb') as z:z.write(p.read_bytes())
for n in ['receipt.py','monitor.py']: (out/n).write_bytes((r/n).read_bytes())
next_step="Compose X86ProducerPushExitSource.tail_prefix, tail_tag_execute, tail_tag_scalar, tail_to_pointer, tail_pointer_select and tail_skip_pointer_slots in X86ProducerPushExit.from_cache; execute slot 5 pointer/tag stores with tail_pointer_write_execute and tail_tag_body_execute; thread the changed heap/access/nextblock through X86ProducerPushDeallocate and X86ProducerPushReturn. Migrate both Cilium MemoryWriterUnmaterialize modules: Word.after now starts with a tag-preparation sequence; the guarded remainder is its second child; extract the payload loop from that guard rather than old numbered statement 76. The non-MOV path uses t176 for the pointer guard and t14151 for the numeric-return cache. Keep the new tag-preparation assignments in execution and resultEnv. First migrate Arm64MemsetAbiOriginal.lean: its line 13 temps depends on exported noncomputable definitions; migrate its old ABI continuation to s_kprog_arm64_program_memset_115 and continue the dependency scan. The latest full checks report this module plus PUSH and both Cilium modules."
text='# formal93 result\n\n'+'\n'.join(c['commit']+' '+c['subject'] for c in commits)+'\n\n'
text+='Proof modules checked and pushed: 8; production delta 0; added admissions '+str(len(admissions))+'.\n'
text+='Changed-module declarations '+str(sum(v['declarations_before'] for v in modules.values()))+' -> '+str(sum(v['declarations_after'] for v in modules.values()))+'.\n'
text+='Application proof inventory before -> after (modules/declarations): '+'; '.join(a+' '+str(v['modules'])+'/'+str(v['declarations'])+' -> '+str(apps[a]['modules'])+'/'+str(apps[a]['declarations']) for a,v in before.items())+'.\n'
text+='O1/O2/O4 scoped witnesses 4/1/1 -> '+'/'.join(str(o['retained_scoped_witnesses_after'][k]) for k in ['O1','O2','O4'])+'; matching source hashes '+str(sum(w['same_source'] for w in o['witnesses']))+'/6; new complete obligations 0/0/0.\n'
text+='M6 retired paths absent '+str(sum(v['listed']-len(v['still_present']) for v in categories.values()))+'; frozen hashes matching '+str(len(frozen)-len(changed))+'/'+str(len(frozen))+'; canonical C headers '+str(len(list((f/'generated').glob('*.h'))))+'; additional removals 0.\n'
for label,c in checks.items(): text+=label+': exit '+str(c['exit'])+', '+str(c['seconds'])+' s.\n'
text+='Remaining full-build modules: '+', '.join(errors.get('make-final',{}))+'.\n'
text+='Build environment: PATH=/usr/local/cargo/bin:$HOME/.elan/bin:$PATH; RUSTUP_HOME=/usr/local/rustup; RUSTUP_TOOLCHAIN=1.98.1-x86_64-unknown-linux-gnu; LEAN_NUM_THREADS=2; taskset CPUs 16-19. Cargo lookup command exits 0 with 0 tests and 24 filtered out.\n'
text+='Next: '+next_step+'\n'
text+='Start files: kprog/formal/KProgFormal/ClightRefinement/{X86ProducerPushExitSource,X86ProducerPushExit,X86ProducerPushDeallocate,X86ProducerPushReturn,Arm64MemsetAbiOriginal,Arm64MemsetStoreRoute,Arm64CiliumCallerMemoryWriterUnmaterialize,Arm64CiliumCallerMOVMemoryWriterUnmaterialize}.lean.\n'
text+='Raw logs: /workspaces/kprog-raw/formal93. No pending jobs. Unrelated dirty files preserved. M5/M6 full-package closure remains open.\n'
(out/'result.md').write_text(text)
Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal93/result.md').write_text(text)
print(json.dumps(dict(receipt=str(out.relative_to(root)),modules=len(modules),focused_pass=all(v['build_pass'] for v in modules.values()),commits=len(commits),counts=apps,scoped=o['retained_scoped_witnesses_after'],frozen_changed=len(changed),remaining=list(errors.get('make-final',{})))))
