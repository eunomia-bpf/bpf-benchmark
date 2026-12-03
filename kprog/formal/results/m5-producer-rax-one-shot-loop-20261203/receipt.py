from pathlib import Path
import json,re,subprocess,hashlib,shutil
root=Path('/workspaces/repository'); formal=root/'kprog/formal'; d=Path(__file__).parent
out=formal/'results/m5-producer-rax-one-shot-loop-20261203'; out.mkdir(parents=True,exist_ok=True)
def git(*args): return subprocess.check_output(['git',*args],cwd=root,text=True).strip()
before=(d/'start-head.txt').read_text().strip()
proof=re.search(r'pushed ([0-9a-f]{40})',(d/'proof-commit.out').read_text()).group(1)
runs={n:json.loads((d/'logs'/(n+'.json')).read_text()) for n in ['store-v2','rax','closure']}
for r in runs.values():
 assert r['exit']==0 and not r['memory_cutoff']
 for name,digest in r['source_hashes'].items():
  path=Path(name); path=path if path.is_absolute() else formal/path
  assert hashlib.sha256(path.read_bytes()).hexdigest()==digest
s=(d/'logs/closure.log').read_text()
qc=len(re.findall("^'[^']+' (?:depends on axioms:|does not depend on any axioms)",s,re.M))
assert qc==42 and 'sorryAx' not in s and 'Lean.ofReduceBool' not in s
allowed={'propext','Classical.choice','Quot.sound','CC.externalFunctionsSem','CC.inlineAssemblySem'}
for a in re.findall(r'depends on axioms: \[(.*?)\]',s,re.S):
 assert set(re.findall(r'(?:CC\.)?[A-Za-z][A-Za-z0-9_.]*',a))<=allowed
def counts(rev):
 prefix='kprog/formal/KProgFormal/ClightRefinement'
 paths=git('ls-tree','-r','--name-only',rev,'--',prefix).splitlines()
 declarations=git('grep','-n','-E',r'^(private |protected |noncomputable )*(theorem|lemma)[[:space:]]',rev,'--',prefix).splitlines()
 result={}
 for app in ['Cilium','BCC','Katran','OTel','Tetragon','Tracee']:
  files={p for p in paths if app in Path(p).name and p.endswith('.lean')}
  result[app]={'modules':len(files),'declarations':sum(line.split(':',3)[1] in files for line in declarations)}
 return result
bc,ac=counts(before),counts(proof)
review='Proof review: two library modules, +38/-13; production +0/-0. The permission-derived single assignment now accepts any continuation and retains every store/readback/frame property. The existing two-step write theorem is derived with the original type. RAX return uses the actual array-tag source loop: sequence entry, loop entry, assignment, skip to break, break exit and sequence exit. Four return/cast steps, two value-store steps and six tag-loop steps total twelve. No premise or axiom is added.'
boundary='This focused check rebuilds X86ProducerGprStore and X86ProducerRaxReturn. Four axiom queries cover their freshly built theorems; thirty-eight use retained dependency artifacts. This step does not establish downstream source compilation. RaxPrefix and GprPrefix migration, the full dependency scan including the 353 previously blocked modules, and the retained 1,317-query suite remain pending. Pointer-valued unsigned-long ADD stays at its imported boundary.'
next_step='Start from KProgFormal/ClightRefinement/X86ProducerRaxPrefix.lean, then X86ProducerGprPrefix.lean. Review /workspaces/.agent-state/kprog-lanes/coordinator/cx/formal42/pending-rax-consumers.patch as an unvalidated draft. Consume the added tagWord tuple member, compose the prefix Star directly instead of prefixRun.sound, migrate Fin 12 ghosts to Fin 7 and Fin 24 source rows to Fin 19, and thread/preserve shared-word row-eight reads through Outcome.frame and actual store frames. The twelve-step RaxReturn proof is now compiled. Use this receipt run.py with /var/tmp/kprog-tmp/formal45/lean and its retained formal43 overlay; rebuild downstream source modules before the full scan and query suite.'
record={'before_head':before,'proof_commits':[proof],'proof_lines':{'added':38,'removed':13},'production_lines':{'added':0,'removed':0},'before_counts':bc,'after_counts':ac,'count_kind':'application-specific source modules/theorem declarations, not full-build counts','runs':runs,'closure_query_count':qc,'fresh_query_count':4,'retained_query_count':38,'sorryAx':False,'Lean_ofReduceBool':False,'new_axioms':0,'stock_verifier_loads':0,'timing_runs':0,'verification_tool_commit_used':None,'complete_task':False,'completed_step':'Actual producer RAX one-shot tag loop and twelve-transition return proof','build_overlay':'/var/tmp/kprog-tmp/formal45/lean','retained_overlay':'/var/tmp/kprog-tmp/formal43/lean','diff_review':review,'boundary':boundary,'next':next_step,'external_blockers':[],'failed_attempts':'The first store attempt rejected malformed angle-bracket syntax in the wrapper. The corrected store-v2, rax and closure checks pass. All attempt logs and source patches are retained.'}
(out/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
rows=['# Producer RAX one-shot tag loop','','Proof commit: '+proof+'.','',review,'']
for name in ['store-v2','rax']:
 r=runs[name]; rows.append(f'{name}: pass; {r["seconds"]:.2f} seconds; peak PSS {r["peak_pss_kib"]:,} KiB. CPUs 16-19, two threads, 8 GiB guard; no cutoff.')
rows+=['42 public axiom queries pass without sorryAx or Lean.ofReduceBool; no new axiom.','','| Application | Before modules/declarations | After modules/declarations |','| --- | ---: | ---: |']
for app,v in bc.items():
 w=ac[app]; rows.append(f'| {app} | {v["modules"]}/{v["declarations"]} | {w["modules"]}/{w["declarations"]} |')
rows+=['','Counts are source inventory at the named commits. Zero stock-verifier loads and timing runs.','',boundary,'',next_step,'','No external blocker. The next dependency is the RAX/GPR prefix interface migration.','']
text='\n'.join(rows); (out/'README.md').write_text(text); (d/'result.md').write_text(text+'\nReceipt: '+str(out.relative_to(root))+'/\n')
for name in ['run.py','PublicQueries.lean','compile.sh','compile-v2.sh','compile.out','compile-v2.out','check-closure.sh','check-closure.out','check.py','proof-commit.out','start-head.txt','receipt.py']:
 shutil.copyfile(d/name,out/name)
shutil.copytree(d/'logs',out/'logs',dirs_exist_ok=True)
(d/'receipt-message.txt').write_text('Record producer RAX one-shot loop proof and prefix handoff\n\nRetain the focused compiles, 42 axiom queries, source inventory, attempt logs and exact next dependency.\n')
print(json.dumps({'proof_commit':proof,'queries':qc,'before_counts':bc,'after_counts':ac,'receipt':str(out)}))
