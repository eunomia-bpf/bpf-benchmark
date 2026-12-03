from pathlib import Path
import hashlib,json,re,subprocess
root=Path('/workspaces/repository'); formal=root/'kprog/formal'; d=Path(__file__).parent
state=Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal49')
def git(*args):return subprocess.check_output(['git',*args],cwd=root,text=True).strip()
before=(d/'start-head.txt').read_text().strip()
proof=re.search(r'pushed ([0-9a-f]{40})',(d/'proof-commit.out').read_text()).group(1)
modules=['X86ProducerStackBaseSource','X86ProducerStackBasePrefix']
runs={m:json.loads((d/'logs'/(m+'.json')).read_text()) for m in modules+['closure']}
for r in runs.values():
 assert r['exit']==0 and not r['memory_cutoff']
 for filename,digest in r['source_hashes'].items():
  p=Path(filename);p=p if p.is_absolute() else formal/p
  assert hashlib.sha256(p.read_bytes()).hexdigest()==digest
  if p.parent==formal/'KProgFormal/ClightRefinement':
   assert hashlib.sha256(subprocess.check_output(['git','show',proof+':'+str(p.relative_to(root))],cwd=root)).hexdigest()==digest
text=(d/'logs/closure.log').read_text()
qc=len(re.findall("^'[^']+' (?:depends on axioms:|does not depend on any axioms)",text,re.M))
assert qc==7 and 'sorryAx' not in text and 'Lean.ofReduceBool' not in text
allowed={'propext','Classical.choice','Quot.sound','CC.externalFunctionsSem','CC.inlineAssemblySem'}
for axioms in re.findall(r'depends on axioms: \[(.*?)\]',text,re.S):
 assert set(re.findall(r'(?:CC\.)?[A-Za-z][A-Za-z0-9_.]*',axioms))<=allowed
paths=git('diff-tree','--no-commit-id','--name-only','-r',proof).splitlines()
assert set(paths)=={'kprog/formal/KProgFormal/ClightRefinement/'+m+'.lean' for m in modules}
stats=git('show','--format=','--numstat',proof).splitlines()
added=sum(int(s.split()[0]) for s in stats);removed=sum(int(s.split()[1]) for s in stats)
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
review='Two proof modules, +20/-11; runtime production +0/-0. Return-address ownership uses local 18, native-base ownership uses local 9, and name-separation certificates use nineteen locals and seven ghost objects. The full source entry preserves all previous typed observations and now explicitly carries the shared tag-word Mint64 zero read through the real return-zero store and kind1 call entry. Noncomputable sections match the imported AST declarations. No theorem premise or axiom is added.'
boundary='Two stack-base entry modules build from current source; seven public theorem axiom queries use these fresh artifacts. Other imports use retained predecessor artifacts. The full dependency scan, including the 353 modules blocked in the earlier scan, and the retained 1,317-query suite remain pending. Pointer-valued unsigned-long ADD stays at its imported boundary.'
next_step='Start at KProgFormal/ClightRefinement/X86ProducerStackBaseReturn.lean, then X86ProducerStackBaseProvider.lean and X86ProducerEntryReady.lean. Migrate the stale native-base local 14 to local 9, add noncomputable declarations where required by the imported AST, and preserve the new shared-word observation from StackBasePrefix through the provider and final-context proofs. Continue downstream migration before the full dependency scan and 1,317-query suite. Use this receipt run.py with /var/tmp/kprog-tmp/formal49/lean; retained imports link to formal48. Unlink only the target olean symlink before rebuilding each module from source.'
record={'before_head':before,'proof_commits':[proof],'proof_lines':{'added':added,'removed':removed},'production_lines':{'added':0,'removed':0},'before_counts':bc,'after_counts':ac,'count_kind':'application-specific source modules/theorem declarations, not full-build counts','runs':runs,'fresh_modules':modules,'closure_query_count':qc,'sorryAx':False,'Lean_ofReduceBool':False,'new_axioms':0,'stock_verifier_loads':0,'timing_runs':0,'verification_tool_commit_used':None,'complete_task':False,'completed_step':'Stack-base call entry preserves the shared tag word','build_overlay':'/var/tmp/kprog-tmp/formal49/lean','retained_overlay':'/var/tmp/kprog-tmp/formal48/lean','diff_review':review,'boundary':boundary,'next':next_step,'external_blockers':[],'failed_attempts':'Initial overlay import failure retained as source-baseline; source-baseline-v2 diagnoses noncomputable AST definitions and stale return-local index. Both migrated source builds and closure pass.'}
(d/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
rows=['# Stack-base entry shared tag-word migration','','Proof commit: '+proof+'.','',review,'','Two source builds pass; seven fresh public theorem axiom queries pass. No sorryAx, Lean.ofReduceBool or new axiom. CPUs 16-19, two threads, 8 GiB guard; no cutoff.','','| Module | Seconds | Peak PSS KiB |','| --- | ---: | ---: |']
for m in modules:
 r=runs[m];rows.append(f'| {m} | {r["seconds"]:.2f} | {r["peak_pss_kib"]:,} |')
rows+=['','| Application | Before modules/declarations | After modules/declarations |','| --- | ---: | ---: |']
for app,v in bc.items():
 w=ac[app];rows.append(f'| {app} | {v["modules"]}/{v["declarations"]} | {w["modules"]}/{w["declarations"]} |')
rows+=['','Counts are source inventory at the named commits. Zero stock-verifier loads and timing runs.','',boundary,'',next_step,'','No external blocker. The completed step ends here; downstream source migration continues next.','']
body='\n'.join(rows);(d/'README.md').write_text(body);(state/'result.md').write_text(body+'\nReceipt: '+str(d.relative_to(root))+'/\n')
(state/'receipt-message.txt').write_text('Record stack-base entry proof migration and continuation\n\nRetain two source builds, seven fresh axiom queries, source inventory, baseline diagnostics and exact next source files.\n')
print(json.dumps({'proof_commit':proof,'fresh_modules':len(modules),'queries':qc,'before_counts':bc,'after_counts':ac,'proof_lines':[added,removed]}))
