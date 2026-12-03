from pathlib import Path
import hashlib,json,re,subprocess
root=Path('/workspaces/repository'); formal=root/'kprog/formal'; d=Path(__file__).parent
state=Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal46')
def git(*args):return subprocess.check_output(['git',*args],cwd=root,text=True).strip()
before=(d/'start-head.txt').read_text().strip()
proof=re.search(r'pushed ([0-9a-f]{40})',(d/'proof-commit.out').read_text()).group(1)
runs={n:json.loads((d/'logs'/(n+'.json')).read_text()) for n in ['rax-prefix-v2','closure']}
for run in runs.values():
 assert run['exit']==0 and not run['memory_cutoff']
 for filename,digest in run['source_hashes'].items():
  path=Path(filename);path=path if path.is_absolute() else formal/path
  assert hashlib.sha256(path.read_bytes()).hexdigest()==digest
s=(d/'logs/closure.log').read_text()
qc=len(re.findall("^'[^']+' (?:depends on axioms:|does not depend on any axioms)",s,re.M))
assert qc==43 and 'sorryAx' not in s and 'Lean.ofReduceBool' not in s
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
review='One proof module, +15/-7; production +0/-0. The RAX prefix consumes the current seven-ghost/nineteen-local contract and composes the entry Star directly. The shared tag-word Mint64 zero read at source row eight survives the actual provider frame and RAX stores through allocated-block separation. Existing outputs remain and no premise or axiom is added.'
boundary='This focused step compiles X86ProducerRaxPrefix from source. One axiom query checks its freshly built from_call theorem; forty-two queries use retained dependency artifacts. The GPR prefix, full dependency scan including the 353 previously blocked modules, and the retained 1,317-query suite remain pending. Pointer-valued unsigned-long ADD stays at its imported boundary.'
next_step='Start from KProgFormal/ClightRefinement/X86ProducerGprPrefix.lean and its imported X86ProducerGprChain/GprStage/GprExecute/GprPair/GprSites modules. Consume the added tagWord tuple member from X86ProducerInitialPrefix.from_call, migrate Fin 12 ghosts to Fin 7 and Fin 24 local rows to Fin 19, compose entryRun directly rather than entryRun.sound, and preserve the source-row-eight shared word through result.outside. Rebuild those dependencies from source to expose actual AST-loop changes before claiming the GPR prefix. Use this receipt run.py and /var/tmp/kprog-tmp/formal46/lean (retained formal45 overlay); unlink only each output olean symlink before compiling its current source. Then continue the full dependency scan and 1,317-query suite.'
record={'before_head':before,'proof_commits':[proof],'proof_lines':{'added':15,'removed':7},'production_lines':{'added':0,'removed':0},'before_counts':bc,'after_counts':ac,'count_kind':'application-specific source modules/theorem declarations, not full-build counts','runs':runs,'closure_query_count':qc,'fresh_query_count':1,'retained_query_count':42,'sorryAx':False,'Lean_ofReduceBool':False,'new_axioms':0,'stock_verifier_loads':0,'timing_runs':0,'verification_tool_commit_used':None,'complete_task':False,'completed_step':'Producer RAX prefix shared-tagword migration','build_overlay':'/var/tmp/kprog-tmp/formal46/lean','retained_overlay':'/var/tmp/kprog-tmp/formal45/lean','diff_review':review,'boundary':boundary,'next':next_step,'external_blockers':[],'failed_attempts':'First compile stopped before elaboration because the new module root lacked dependency symlinks. The formal45 build-artifact overlay was linked into formal46; rax-prefix-v2 and closure pass. Both attempts and patches are retained.'}
(d/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
r=runs['rax-prefix-v2']; rows=['# Producer RAX prefix shared tag-word migration','','Proof commit: '+proof+'.','',review,'',f'RAX prefix: pass; {r["seconds"]:.2f} seconds; peak PSS {r["peak_pss_kib"]:,} KiB. CPUs 16-19, two threads, 8 GiB guard; no cutoff.','43 axiom queries pass without sorryAx or Lean.ofReduceBool; no new axiom.','','| Application | Before modules/declarations | After modules/declarations |','| --- | ---: | ---: |']
for app,v in bc.items():
 w=ac[app];rows.append(f'| {app} | {v["modules"]}/{v["declarations"]} | {w["modules"]}/{w["declarations"]} |')
rows+=['','Counts are source inventory at the named commits. Zero stock-verifier loads and timing runs.','',boundary,'',next_step,'','No external blocker. The next dependency is the GPR prefix and its source-level dependency migration.','']
text='\n'.join(rows);(d/'README.md').write_text(text);(state/'result.md').write_text(text+'\nReceipt: '+str(d.relative_to(root))+'/\n')
(state/'receipt-message.txt').write_text('Record producer RAX prefix proof and GPR continuation\n\nRetain the focused compile, 43 axiom queries, source inventory, attempt logs and exact next dependency.\n')
print(json.dumps({'proof_commit':proof,'queries':qc,'before_counts':bc,'after_counts':ac,'receipt':str(d)}))
