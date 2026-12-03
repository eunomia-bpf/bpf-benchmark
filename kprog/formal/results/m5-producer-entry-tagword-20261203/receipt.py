from pathlib import Path
import hashlib,json,re,subprocess
root=Path('/workspaces/repository');formal=root/'kprog/formal';d=Path(__file__).parent
state=Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal51')
def git(*args):return subprocess.check_output(['git',*args],cwd=root,text=True).strip()
before=(d/'start-head.txt').read_text().strip()
proof=re.search(r'pushed ([0-9a-f]{40})',(d/'proof-commit.out').read_text()).group(1)
modules=['X86ProducerHeaderBound','X86ProducerContextSetup']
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
assert qc==10 and 'sorryAx' not in text and 'Lean.ofReduceBool' not in text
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
review=f'Two proof modules, +{added}/-{removed}; runtime production +0/-0. HeaderBound uses nineteen source locals and the existing 79-transition header proof. ContextSetup follows the original RDI array-tag loop for 15 setup transitions and 94 transitions through the header. All readbacks, frames, access and frontier conclusions remain. Source-cut header composition interfaces explicitly require the numeric shared-word read already required by HeaderComplete; the setup stores preserve it by original source-local separation. EntryReady will derive this observation from StackBasePrefix and StackBaseProvider. No axiom is added.'
boundary='Two modules build from current source and ten fresh axiom queries use their artifacts. Other imports use retained predecessor artifacts. The full dependency scan, including the earlier 353 blocked modules, and the retained 1,317-query suite remain pending. Pointer-valued unsigned-long ADD stays at its imported boundary.'
next_step='Start at KProgFormal/ClightRefinement/X86ProducerEntryReady.lean. Its dependencies X86ProducerHeaderBound and X86ProducerContextSetup now source-build. Add a noncomputable section, migrate Fin 24 to Fin 19, native-base local 14 to 9, return local 23 to 18, and Fin 12 ghosts to Fin 7. Bind tagWord in the StackBasePrefix.from_call tuple immediately after ghostReads. Pass the new ContextSetup.to_first_call_with_reads tagWord premise using: intro source; exact <0, (stack.shared_word source).trans (tagWord source)> (Lean tuple notation). Expose the shared-word zero read in Result and preserve it through final context setup using its outside frame and original local separation. Retain the full-entry inputs6/inputs1 premises. Compile EntryReady, then follow downstream imports before the full dependency scan and 1,317-query suite. Use this receipt run.py and /var/tmp/kprog-tmp/formal51/lean, which links retained imports from formal50. Unlink only each target olean symlink before building its source.'
failed=[]
for label in ['initial-X86ProducerHeaderBound','source-loop-X86ProducerContextSetup']:
 failed.append({'label':label,'run':json.loads((d/'logs'/(label+'.json')).read_text()),'diagnosis': 'Initial overlay omitted generated Clight import directories; complete retained import overlay installed.' if label.startswith('initial') else 'source_setup exposed the original one-iteration array-tag loop; proof now models it.'})
record={'before_head':before,'proof_commits':[proof],'proof_lines':{'added':added,'removed':removed},'production_lines':{'added':0,'removed':0},'before_counts':bc,'after_counts':ac,'count_kind':'application-specific source modules/theorem declarations, not full-build counts','runs':runs,'fresh_modules':modules,'closure_query_count':qc,'sorryAx':False,'Lean_ofReduceBool':False,'new_axioms':0,'stock_verifier_loads':0,'timing_runs':0,'verification_tool_commit_used':None,'complete_task':False,'completed_step':'Header binding and context setup migrated to shared tag-word layout and actual RDI tag loop','build_overlay':'/var/tmp/kprog-tmp/formal51/lean','retained_overlay':'/var/tmp/kprog-tmp/formal50/lean','diff_review':review,'boundary':boundary,'next':next_step,'external_blockers':[],'failed_attempts':failed}
(d/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
rows=['# Producer context and header shared tag-word migration','','Proof commit: '+proof+'.','',review,'','Two source builds pass; ten fresh public theorem axiom queries pass. No sorryAx, Lean.ofReduceBool or new axiom. CPUs 16-19, two threads, 8 GiB guard; no cutoff.','','| Module | Seconds | Peak PSS KiB |','| --- | ---: | ---: |']
for m in modules:
 r=runs[m];rows.append(f'| {m} | {r["seconds"]:.2f} | {r["peak_pss_kib"]:,} |')
rows+=['','| Application | Before modules/declarations | After modules/declarations |','| --- | ---: | ---: |']
for app,v in bc.items():
 w=ac[app];rows.append(f'| {app} | {v["modules"]}/{v["declarations"]} | {w["modules"]}/{w["declarations"]} |')
rows+=['','Counts are source inventory at the named commits. Zero stock-verifier loads and timing runs.','',boundary,'','The initial import-overlay failure and the source-loop mismatch are retained in logs and receipt.json.','',next_step,'','No external blocker. This prerequisite migration step is complete.','']
body='\n'.join(rows);(d/'README.md').write_text(body);(state/'result.md').write_text(body+'\nReceipt: '+str(d.relative_to(root))+'/\n')
(state/'receipt-message.txt').write_text('Record producer context and header proof migration\n\nRetain two source builds, ten fresh axiom queries, source inventory, initial build diagnostics and the exact entry-ready handoff.\n')
print(json.dumps({'proof_commit':proof,'fresh_modules':len(modules),'queries':qc,'before_counts':bc,'after_counts':ac,'proof_lines':[added,removed]}))
