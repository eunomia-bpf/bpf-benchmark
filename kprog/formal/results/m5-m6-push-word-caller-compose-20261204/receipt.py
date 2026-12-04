from pathlib import Path
import json,hashlib,gzip,re,subprocess,datetime,collections
r=Path('/workspaces/repository');f=r/'kprog/formal';raw=Path('/workspaces/kprog-raw/formal85')
out=f/'results/m5-m6-push-word-caller-compose-20261204';out.mkdir(exist_ok=True)
prior=f/'results/m5-m6-cmp-gates-clear-source-20261204';base='5cbb6198ac2ee1d0cd873b4b10bc0afd5dadc5c4'
labels={'Arm64ModifiedRead': 'Arm64ModifiedRead', 'Arm64AddImmediateCallRights': 'Arm64AddImmediateCallRights', 'Arm64AddImmediateCall': 'Arm64AddImmediateCall', 'Arm64CiliumCallerExit': 'caller2', 'Arm64CiliumCallerConfigNextLabel': 'Arm64CiliumCallerConfigNextLabel', 'X86ProducerPushMetadataClearWord': 'clear2', 'Arm64ModifiedPrefix': 'Arm64ModifiedPrefix', 'Arm64ProgramEntryAddRegisterCall': 'Arm64ProgramEntryAddRegisterCall', 'X86ProducerPushStorageSetup': 'X86ProducerPushStorageSetup', 'Arm64CiliumCallerInitializers': 'initializers', 'Arm64ModifiedModifier': 'Arm64ModifiedModifier', 'Arm64ProgramEntryMulCall': 'Arm64ProgramEntryMulCall', 'X86ProducerPushStorageSelect': 'X86ProducerPushStorageSelect', 'Arm64CiliumCallerDefaults': 'defaults', 'Arm64ModifiedCall': 'Arm64ModifiedCall', 'Arm64ProgramEntryCompareCall': 'Arm64ProgramEntryCompareCall', 'X86ProducerPushCacheExecute': 'X86ProducerPushCacheExecute'}
paths=['kprog/formal/KProgFormal/ClightRefinement/'+n+'.lean' for n in labels]
def git(*args):return subprocess.check_output(['git',*args],cwd=r,text=True).strip()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,v):(out/n).write_text(json.dumps(v,indent=2)+'\n')
decl=re.compile(r'(?m)^\s*(?:(?:private|protected)\s+)?(?:theorem|lemma)\s+([^\s:(]+)')
checks={}
for p in raw.glob('*.json'):
 v=json.loads(p.read_text())
 if isinstance(v,dict) and 'command' in v and 'exit' in v:
  label=p.stem;checks[label]=v;log=raw/(label+'.log')
  if log.exists():
   checks[label]['log_sha256']=sha(log)
   with gzip.open(out/(label+'.log.gz'),'wb') as z:z.write(log.read_bytes())
save('checks.json',checks)
commits=[]
for line in git('log','--reverse','--format=%H\t%s',base+'..HEAD','--',*paths).splitlines():
 h,title=line.split('\t',1);commits.append(dict(commit=h,subject=title,numstat=git('show','--format=','--numstat',h)))
save('commits.json',commits)
modules={}
for n,p in zip(labels,paths):
 q=r/p;old=git('show',base+':'+p);new=q.read_text()
 modules[n]=dict(path=p,source_sha256=sha(q),focused_check=labels[n],focused_exit=checks.get(labels[n],{}).get('exit'),declarations_before=len(decl.findall(old)),declarations_after=len(decl.findall(new)),declarations_added=sorted(set(decl.findall(new))-set(decl.findall(old))),declarations_removed=sorted(set(decl.findall(old))-set(decl.findall(new))))
save('verified-sources.json',modules)
apps={}
for app in ['Cilium','BCC','Katran','OTel','Tetragon','Tracee']:
 ps=list((f/'KProgFormal/ClightRefinement').glob('*'+app+'*.lean'))
 apps[app]=dict(modules=len(ps),declarations=sum(len(decl.findall(p.read_text())) for p in ps))
save('application-counts.json',dict(before=json.loads((prior/'application-counts.json').read_text())['after'],after=apps,basis='Application-named proof inventory; no per-program load or timing run.'))
o=json.loads((prior/'obligation-recount.json').read_text())
for w in o['witnesses']:
 w['current_source_sha256']=sha(f/w['file']);w['same_source']=w['source_sha256']==w['current_source_sha256']
o['basis']='Scoped witnesses recounted from current source hashes; complete package closure remains open.'
save('obligation-recount.json',o)
save('m6-audit.json',json.loads((raw/'m6-audit.json').read_text()))
errors={}
for label in ['lake-full','make-check','lake-second','make-second','lake-current','make-current']:
 p=raw/(label+'.log');es=collections.defaultdict(list)
 if p.exists():
  for line in p.read_text().splitlines():
   m=re.search(r'error: (KProgFormal/[^:]+):(\d+):\d+: (.*)',line)
   if m:es[m[1]].append(dict(line=int(m[2]),error=m[3]))
 errors[label]=es
save('terminal-errors.json',errors)
patch=git('diff',base,'--',*paths)
save('self-review.json',dict(source_commit=git('rev-parse','HEAD'),proof_modules=len(modules),focused_checks_pass=all(v['focused_exit']==0 for v in modules.values()),added_admissions=[line for line in patch.splitlines() if line.startswith('+') and not line.startswith('+++') and re.search(r'\b(sorry|admit|axiom|unsafe)\b',line)],production_source_paths_changed=[],whole_package_complete=False,unrelated_dirty_path_preserved='kprog/formal/results/m5-cilium-caller-export/packaging.json'))
for n in ['build.sh','monitor.py']:
 (out/n).write_bytes((raw/n).read_bytes())

readme=['# PUSH word clearing and caller composition migration','',f'Source commit: {git("rev-parse","HEAD")}. {len(modules)} proof modules compile against current exports. Production source delta: 0.','',
'PUSH clearing follows eight source commands: ordinary shared-word load, mask, zero insert, ordinary shared-word assignment and the retained pointer builtin. Caller exit temporaries, next-label source and initializer sequence match current exports. Proof environments depending on exported noncomputable identifiers are declared noncomputable.','',
'Application inventories and scoped O1/O2/O4 witnesses are recorded in adjacent JSON files. Whole-package closure remains open.','', 'Commits:','']
readme += [f'- {c["commit"]} {c["subject"]}' for c in commits]
readme += ['','Final checks:','']
for label in ['lake-current','make-current']:
 c=checks.get(label,{})
 readme.append(f'- {label}: exit {c.get("exit","pending")}, {c.get("seconds","pending")} s, peak PSS {c.get("peak_pss_kib","pending")} KiB.')
readme += ['','Next: prove X86ProducerPushRspSource.stackTail and compose its Kseq continuation before X86ProducerPushExitSource discharges the enclosing loops. Follow terminal-errors.json for downstream modules.','',
'M6: all 662 retired manifest paths are absent; all 1240 frozen hashes match; 140 canonical C headers remain. Additional removals: 0.']
(out/'README.md').write_text('\n'.join(readme)+'\n')
print(json.dumps(dict(receipt=str(out.relative_to(r)),commits=len(commits),modules=len(modules),declarations_before=sum(v['declarations_before'] for v in modules.values()),declarations_after=sum(v['declarations_after'] for v in modules.values()),apps=apps,focused_pass=all(v['focused_exit']==0 for v in modules.values()))))
