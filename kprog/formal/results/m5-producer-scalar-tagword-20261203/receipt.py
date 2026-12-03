from pathlib import Path
import hashlib,json,re,subprocess
root=Path('/workspaces/repository');formal=root/'kprog/formal';d=Path(__file__).parent
state=Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal48')
def git(*args):return subprocess.check_output(['git',*args],cwd=root,text=True).strip()
before=(d/'start-head.txt').read_text().strip()
proof=re.search(r'pushed ([0-9a-f]{40})',(d/'proof-commit.out').read_text()).group(1)
modules=['X86ProducerScalar'+m for m in ['Source','Store','Value','Execute','Stage','Chain','Initialize','Prefix']]
runs={m:json.loads((d/'logs'/(m+'-v2.json')).read_text()) for m in modules}
runs['closure']=json.loads((d/'logs/closure.json').read_text())
for r in runs.values():
 assert r['exit']==0 and not r['memory_cutoff']
 for filename,digest in r['source_hashes'].items():
  p=Path(filename);p=p if p.is_absolute() else formal/p
  assert hashlib.sha256(p.read_bytes()).hexdigest()==digest
  if p.parent==formal/'KProgFormal/ClightRefinement':
   assert hashlib.sha256(subprocess.check_output(['git','show',proof+':'+str(p.relative_to(root))],cwd=root)).hexdigest()==digest
text=(d/'logs/closure.log').read_text()
qc=len(re.findall("^'[^']+' (?:depends on axioms:|does not depend on any axioms)",text,re.M))
assert qc==19 and 'sorryAx' not in text and 'Lean.ofReduceBool' not in text
allowed={'propext','Classical.choice','Quot.sound','CC.externalFunctionsSem','CC.inlineAssemblySem'}
for axioms in re.findall(r'depends on axioms: \[(.*?)\]',text,re.S):
 assert set(re.findall(r'(?:CC\.)?[A-Za-z][A-Za-z0-9_.]*',axioms))<=allowed
assert len(git('diff-tree','--no-commit-id','--name-only','-r',proof).splitlines())==8
stat=git('show','--format=','--numstat',proof).splitlines()
added=sum(int(s.split()[0]) for s in stat);removed=sum(int(s.split()[1]) for s in stat)
def counts(rev):
 prefix='kprog/formal/KProgFormal/ClightRefinement'
 paths=git('ls-tree','-r','--name-only',rev,'--',prefix).splitlines()
 decls=git('grep','-n','-E',r'^(private |protected |noncomputable )*(theorem|lemma)[[:space:]]',rev,'--',prefix).splitlines()
 result={}
 for app in ['Cilium','BCC','Katran','OTel','Tetragon','Tracee']:
  files={p for p in paths if app in Path(p).name and p.endswith('.lean')}
  result[app]={'modules':len(files),'declarations':sum(line.split(':',3)[1] in files for line in decls)}
 return result
bc,ac=counts(before),counts(proof)
review='Eight proof modules, +56/-24; runtime production +0/-0. Scalar source cuts are derived from the actual post-GPR sequence instead of stale numbered AST names. Base/scalar/return store rows use the current nineteen-local layout; ghost framing uses seven objects. The complete original eight provider/store sites retain traces, typed readbacks, caller and context frames. The shared tag-word Mint64 zero read is derived through the same scalar execution. Added noncomputable sections match imported AST declarations. No theorem premise or axiom is added.'
boundary='Eight scalar modules build from current source; nineteen public theorem axiom queries use these fresh artifacts. Other imports use retained predecessor artifacts. The full dependency scan, including the 353 modules blocked in the earlier scan, and the retained 1,317-query suite remain pending. Pointer-valued unsigned-long ADD stays at its imported boundary.'
next_step='Start at KProgFormal/ClightRefinement/X86ProducerStackBaseSource.lean and X86ProducerStackBasePrefix.lean, the next scalar-prefix importer. Migrate their old local/ghost contracts and preserve the scalar-prefix shared-word output through return-zero and the kind1 source call. Continue through the downstream source proofs, then the full dependency scan and the 1,317-query suite. Use this receipt run.py with /var/tmp/kprog-tmp/formal48/lean; retained imports link to formal47. Unlink only each target olean symlink before rebuilding that module from source.'
record={'before_head':before,'proof_commits':[proof],'proof_lines':{'added':added,'removed':removed},'production_lines':{'added':0,'removed':0},'before_counts':bc,'after_counts':ac,'count_kind':'application-specific source modules/theorem declarations, not full-build counts','runs':runs,'fresh_modules':modules,'closure_query_count':qc,'fresh_query_count':qc,'sorryAx':False,'Lean_ofReduceBool':False,'new_axioms':0,'stock_verifier_loads':0,'timing_runs':0,'verification_tool_commit_used':None,'complete_task':False,'completed_step':'Producer scalar initialization preserves the shared tag word','build_overlay':'/var/tmp/kprog-tmp/formal48/lean','retained_overlay':'/var/tmp/kprog-tmp/formal47/lean','diff_review':review,'boundary':boundary,'next':next_step,'external_blockers':[],'failed_attempts':'Initial ScalarSource rebuild diagnosed stale numbered AST source cuts. Its failed log and start patch are retained. Eight v2 compiles and closure pass.'}
(d/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
rows=['# Producer scalar shared tag-word migration','','Proof commit: '+proof+'.','',review,'','Eight source builds pass; 19 fresh public theorem axiom queries pass. No sorryAx, Lean.ofReduceBool or new axiom. CPUs 16-19, two threads, 8 GiB guard; no cutoff.','','| Module | Seconds | Peak PSS KiB |','| --- | ---: | ---: |']
for m in modules:
 r=runs[m];rows.append(f'| {m} | {r["seconds"]:.2f} | {r["peak_pss_kib"]:,} |')
rows+=['','| Application | Before modules/declarations | After modules/declarations |','| --- | ---: | ---: |']
for app,v in bc.items():
 w=ac[app];rows.append(f'| {app} | {v["modules"]}/{v["declarations"]} | {w["modules"]}/{w["declarations"]} |')
rows+=['','Counts are source inventory at the named commits. Zero stock-verifier loads and timing runs.','',boundary,'',next_step,'','No external blocker. The completed step ends here; downstream source migration continues next.','']
body='\n'.join(rows);(d/'README.md').write_text(body);(state/'result.md').write_text(body+'\nReceipt: '+str(d.relative_to(root))+'/\n')
(state/'receipt-message.txt').write_text('Record scalar initialization proof migration and continuation\n\nRetain eight source builds, nineteen fresh axiom queries, source inventory, initial AST diagnosis and exact next source files.\n')
print(json.dumps({'proof_commit':proof,'fresh_modules':len(modules),'queries':qc,'before_counts':bc,'after_counts':ac,'proof_lines':[added,removed]}))
