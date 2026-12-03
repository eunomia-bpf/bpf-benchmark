from pathlib import Path
import hashlib,json,re,subprocess
root=Path('/workspaces/repository');formal=root/'kprog/formal';d=Path(__file__).parent
state=Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal52')
def git(*args):return subprocess.check_output(['git',*args],cwd=root,text=True).strip()
before=(d/'start-head.txt').read_text().strip()
proof=re.search(r'pushed ([0-9a-f]{40})',(d/'proof-commit.out').read_text()).group(1)
module='X86ProducerEntryReady'
runs={label:json.loads((d/'logs'/(label+'.json')).read_text()) for label in [module,'closure']}
for r in runs.values():
 assert r['exit']==0 and not r['memory_cutoff']
 for filename,digest in r['source_hashes'].items():
  p=Path(filename);p=p if p.is_absolute() else formal/p
  assert hashlib.sha256(p.read_bytes()).hexdigest()==digest
  if p.parent==formal/'KProgFormal/ClightRefinement':
   assert hashlib.sha256(subprocess.check_output(['git','show',proof+':'+str(p.relative_to(root))],cwd=root)).hexdigest()==digest
text=(d/'logs/closure.log').read_text()
qc=len(re.findall("^'[^']+' (?:depends on axioms:|does not depend on any axioms)",text,re.M))
assert qc==2 and 'sorryAx' not in text and 'Lean.ofReduceBool' not in text
allowed={'propext','Classical.choice','Quot.sound','CC.externalFunctionsSem','CC.inlineAssemblySem'}
for axioms in re.findall(r'depends on axioms: \[(.*?)\]',text,re.S):
 assert set(re.findall(r'(?:CC\.)?[A-Za-z][A-Za-z0-9_.]*',axioms))<=allowed
assert git('diff-tree','--no-commit-id','--name-only','-r',proof)=='kprog/formal/KProgFormal/ClightRefinement/'+module+'.lean'
stats=git('show','--format=','--numstat',proof).splitlines();added=sum(int(s.split()[0]) for s in stats);removed=sum(int(s.split()[1]) for s in stats)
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
review=f'One proof module, +{added}/-{removed}; runtime production +0/-0. EntryReady uses nineteen source locals, base row 9, return row 18 and seven ghost locals. The zero shared-word input of ContextSetup is derived from StackBasePrefix.tagWord and StackBaseProvider.shared_word. Original local separation and the combined setup/provider frame preserve this observation to the first PUSH. Result exposes shared_word. The kind6 and kind1 full-entry premises and all original readbacks, frames, access and frontier conclusions remain. No axiom is added.'
boundary='EntryReady builds from current source and both fresh public theorem axiom queries use its new artifact. Imports use the retained formal51 overlay and its predecessors. The full dependency scan, including the earlier 353 blocked modules, and the retained 1,317-query suite remain pending. Pointer-valued unsigned-long ADD stays at its imported boundary.'
next_step='Compile the two direct EntryReady importers KProgFormal/ClightRefinement/X86ProducerPushCall.lean and X86ProducerSubCall.lean against /var/tmp/kprog-tmp/formal52/lean, then follow their downstream modules and resolve source failures before the full dependency scan and 1,317-query suite. These two source files still lack a noncomputable section. Start from this receipt run.py and compile.sh. The overlay links all retained formal51 artifacts; unlink only a target olean symlink before building its source. The original dependency scanner and query suite are coordinator/cx/formal16/topo-guarded.py and PublicQueries-final-source2.lean; adapt their import/output paths to the current overlay and keep raw logs on the PVC. Do not treat retained artifacts as a completed current-source scan.'
record={'before_head':before,'proof_commits':[proof],'proof_lines':{'added':added,'removed':removed},'production_lines':{'added':0,'removed':0},'before_counts':bc,'after_counts':ac,'count_kind':'application-specific source modules/theorem declarations, not full-build counts','runs':runs,'fresh_modules':[module],'closure_query_count':qc,'sorryAx':False,'Lean_ofReduceBool':False,'new_axioms':0,'stock_verifier_loads':0,'timing_runs':0,'verification_tool_commit_used':None,'complete_task':False,'completed_step':'EntryReady shared tag-word derivation and preservation','build_overlay':'/var/tmp/kprog-tmp/formal52/lean','retained_overlay':'/var/tmp/kprog-tmp/formal51/lean','diff_review':review,'boundary':boundary,'next':next_step,'external_blockers':[],'failed_attempts':[]}
(d/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
rows=['# Producer entry readiness shared tag-word migration','','Proof commit: '+proof+'.','',review,'','The source build and two fresh public theorem axiom queries pass. No sorryAx, Lean.ofReduceBool or new axiom. CPUs 16-19, two threads, 8 GiB guard; no cutoff.','','| Module | Seconds | Peak PSS KiB |','| --- | ---: | ---: |']
for label,r in runs.items():rows.append(f'| {label} | {r["seconds"]:.2f} | {r["peak_pss_kib"]:,} |')
rows+=['','| Application | Before modules/declarations | After modules/declarations |','| --- | ---: | ---: |']
for app,v in bc.items():
 w=ac[app];rows.append(f'| {app} | {v["modules"]}/{v["declarations"]} | {w["modules"]}/{w["declarations"]} |')
rows+=['','Counts are source inventory at the named commits. Zero stock-verifier loads and timing runs.','',boundary,'',next_step,'','No external blocker. This entry-readiness migration step is complete.','']
body='\n'.join(rows);(d/'README.md').write_text(body);(state/'result.md').write_text(body+'\nReceipt: '+str(d.relative_to(root))+'/\n')
(state/'receipt-message.txt').write_text('Record producer entry readiness shared-word proof\n\nRetain source build, two public axiom queries, application inventory and the exact downstream handoff.\n')
print(json.dumps({'proof':proof,'queries':qc,'before_counts':bc,'after_counts':ac,'proof_lines':[added,removed]}))
