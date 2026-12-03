from pathlib import Path
import subprocess,json,hashlib,re,shutil
root=Path('/workspaces/repository'); d=Path(__file__).parent
out=root/'kprog/formal/results/m5-producer-header-store-tagword-20261203';out.mkdir(parents=True,exist_ok=True)
def git(*args):return subprocess.check_output(['git',*args],cwd=root,text=True).strip()
before=(d/'start-head.txt').read_text().strip()
proof=re.search(r'pushed ([0-9a-f]{40})',(d/'proof-commit.out').read_text()).group(1)
def counts(rev):
 prefix='kprog/formal/KProgFormal/ClightRefinement'
 paths=git('ls-tree','-r','--name-only',rev,'--',prefix).splitlines()
 decls=git('grep','-n','-E',r'^(private |protected |noncomputable )*(theorem|lemma)[[:space:]]',rev,'--',prefix).splitlines()
 result={}
 for app in ['Cilium','BCC','Katran','OTel','Tetragon','Tracee']:
  ps={p for p in paths if app in Path(p).name and p.endswith('.lean')}
  result[app]={'modules':len(ps),'declarations':sum(line.split(':',3)[1] in ps for line in decls)}
 return result
bc,ac=counts(before),counts(proof)
compile_record=json.loads((d/'logs/X86ProducerHeaderStore-v1.json').read_text())
query_record=json.loads((d/'logs/closure.json').read_text())
for record in [compile_record,query_record]:
 assert record['exit']==0 and not record['memory_cutoff']
 for src,h in record['source_hashes'].items():assert hashlib.sha256((root/'kprog/formal'/src).read_bytes()).hexdigest()==h
q=(d/'logs/closure.log').read_text();assert q.count('depends on axioms')==7
assert 'sorryAx' not in q and 'Lean.ofReduceBool' not in q
next_step=('Migrate kprog/formal/KProgFormal/ClightRefinement/X86ProducerHeaderInitialize.lean: replace the 24 source rows with 19 and prove the resulting 57 internal transitions, using X86ProducerHeaderStore.write from this step. Then migrate X86ProducerHeaderViews.lean and X86ProducerHeaderComplete.lean to the shared word at source row 8 and six pointer rows 2 through 7; derive initialized numeric shared-word reads from the preceding volatile source store. Continue the retained formal16 downstream drafts, full dependency scan and 1,317-query suite. Pointer-valued unsigned-long ADD stays at its imported boundary.')
summary=('X86ProducerHeaderStore now proves all 19 actual header-pointer assignments with the 184-byte binding record and the shared volatile tag-word pointer type. Each assignment retains its three source transitions, exact readback, neighboring slots, other blocks, permissions, frontier and frame conclusions.')
record={'before_head':before,'proof_commit':proof,'production_commit':None,'production_lines':{'added':0,'removed':0},'proof_lines':{'added':6,'removed':6},'before_counts':bc,'after_counts':ac,'count_kind':'application-specific source modules/theorem declarations; full dependency scan pending','compiled_modules':['X86ProducerHeaderStore'],'compiler_receipts':{'X86ProducerHeaderStore':compile_record},'queries':query_record,'closure_query_count':7,'sorryAx':False,'Lean_ofReduceBool':False,'closure_axioms':['propext','Classical.choice','Quot.sound','CC.externalFunctionsSem','CC.inlineAssemblySem'],'imported_semantics':'The write theorem uses the existing CompCert external-function and inline-assembly semantic parameters through source transitions. No new axiom is declared.','stock_verifier_loads':0,'verification_tool_commit_used':None,'timing_runs':0,'full_scan_rerun':False,'retained_1317_query_suite_rerun':False,'complete_task':False,'completed_step':'producer header store migration','next':next_step,'external_blockers':[],'remaining_proof_blockers':['HeaderInitialize, HeaderViews, HeaderComplete and downstream proof migration'],'build_overlay':'/var/tmp/kprog-tmp/formal33/lean','prerequisite_artifacts':'symlink overlay from formal32; Store artifact freshly compiled from current source','parent_handoff':'/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal32/result.md','diff_review':'proof-only scope, six lines replaced, existing operational and allocation premises retained; zero new declarations'}
(out/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
rows=['# Producer header store migration','',summary,'',f'Proof commit: {proof}. Production +0/-0; library proof +6/-6.','',
'Store compiles from current source. Seven public closure queries exclude sorryAx and Lean.ofReduceBool. The write theorem uses the existing CC.externalFunctionsSem and CC.inlineAssemblySem semantic parameters in addition to propext, Classical.choice and Quot.sound; no new axiom is declared. The other six queries depend on propext, Classical.choice and Quot.sound.','',
'| Module | Result | Seconds | Peak PSS KiB |','| --- | --- | ---: | ---: |',f'| X86ProducerHeaderStore | pass | {compile_record["seconds"]:.2f} | {compile_record["peak_pss_kib"]:,} |','',
'One compiler, CPUs 16-19, 8 GiB PSS guard; no cutoff. The formal32 prerequisite artifact overlay was reused with Store freshly compiled. Source hashes, patches, commands and logs are retained.','',
'| Application | Before modules/declarations | After modules/declarations |','| --- | ---: | ---: |']
for app,v in bc.items(): rows.append(f'| {app} | {v["modules"]}/{v["declarations"]} | {ac[app]["modules"]}/{ac[app]["declarations"]} |')
rows+=['','Counts are source inventory at the named commits. Full dependency compilation and the 1,317-query suite remain pending. Zero stock-verifier loads and timing runs.','',
'Focused diff review: six lines replaced; existing source evaluations, memory ownership and frame premises retained; zero new declarations. Per the task prompt, this proof-only step was edited in the shared formal tree and committed through the private-index helper.','',next_step,'','No external blocker. The next proof step is HeaderInitialize.','']
(out/'README.md').write_text('\n'.join(rows));(d/'result.md').write_text('\n'.join(rows)+f'\nReceipt: {out.relative_to(root)}/\n')
for name in ['run.py','PublicQueries.lean','compile.sh','check-closure.sh','receipt.py','compile-v1.out','check-closure.out','proof-commit.out']:shutil.copyfile(d/name,out/name)
shutil.copytree(d/'logs',out/'logs',dirs_exist_ok=True)
print(json.dumps({'proof_commit':proof,'before_counts':bc,'after_counts':ac,'closure_queries':7,'receipt':str(out)}))
