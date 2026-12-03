from pathlib import Path
import subprocess,json,hashlib,re,shutil
root=Path('/workspaces/repository');d=Path(__file__).parent
out=root/'kprog/formal/results/m5-producer-header-views-tagword-20261203';out.mkdir(parents=True,exist_ok=True)
def git(*args):return subprocess.check_output(['git',*args],cwd=root,text=True).strip()
before=(d/'start-head.txt').read_text().strip();proof=re.search(r'pushed ([0-9a-f]{40})',(d/'proof-commit.out').read_text()).group(1)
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
compile_record=json.loads((d/'logs/X86ProducerHeaderViews-v2.json').read_text());query_record=json.loads((d/'logs/closure.json').read_text())
for record in [compile_record,query_record]:
 assert record['exit']==0 and not record['memory_cutoff']
 for src,h in record['source_hashes'].items():
  src=Path(src);src=src if src.is_absolute() else root/'kprog/formal'/src
  assert hashlib.sha256(src.read_bytes()).hexdigest()==h
q=(d/'logs/closure.log').read_text();assert q.count('depends on axioms')==10 and 'sorryAx' not in q and 'Lean.ofReduceBool' not in q
lines=git('show','--format=','--numstat',proof).splitlines();assert len(lines)==1
added,removed,_=lines[0].split('\t')
next_step=('Start at kprog/formal/KProgFormal/ClightRefinement/X86ProducerHeaderComplete.lean: migrate Fin 24 to the actual Fin 19 source rows and the 72-transition header component to 57, pass the explicit tagWord source-cut premise into initialized_views_with_reads, preserve View.words across context stores using source/header separation, and use X86CallFrameClearWord.pointerOffset for the six pointer rows. Then derive this tagWord premise from the actual preceding volatile initializer by migrating X86ProducerGhostSource.lean, X86ProducerGhostStore.lean and X86ProducerGhostInitialize.lean and carrying its read across the provider/setup prefix. Continue downstream drafts, full dependency scan and the retained 1,317-query suite. Pointer-valued unsigned-long ADD stays at its imported boundary.')
summary=('X86ProducerHeaderViews now uses the actual 19 source rows and 57 transitions, shared tag-word row 8 at header offset 64, and six pointer rows 2 through 7. Allocation derives writable 64-bit rights, separation and lifetime; the header stores preserve the numeric tag-word read and all existing frame/readback conclusions.')
boundary=('The numeric shared-word read is an explicit new source-cut premise in both exported view theorems. Their start memory is arbitrary except for access equality, so those 19 header-pointer stores cannot establish initialized numeric data. This step proves preservation of that read. Its derivation from the earlier volatile initializer and composition through the intervening prefix remain open. No whole-producer initialization theorem is claimed.')
record={'before_head':before,'proof_commit':proof,'production_commit':None,'production_lines':{'added':0,'removed':0},'proof_lines':{'added':int(added),'removed':int(removed)},'before_counts':bc,'after_counts':ac,'count_kind':'application-specific source modules/theorem declarations; full dependency scan pending','compiled_modules':['X86ProducerHeaderViews'],'compiler_receipts':{'X86ProducerHeaderViews':compile_record},'queries':query_record,'closure_query_count':10,'sorryAx':False,'Lean_ofReduceBool':False,'closure_axioms':['propext','Classical.choice','Quot.sound','CC.externalFunctionsSem','CC.inlineAssemblySem'],'new_axioms':0,'source_cut_boundary':boundary,'stock_verifier_loads':0,'verification_tool_commit_used':None,'timing_runs':0,'full_scan_rerun':False,'retained_1317_query_suite_rerun':False,'complete_task':False,'completed_step':'producer header views migration with explicit shared-word read at source cut','next':next_step,'external_blockers':[],'remaining_proof_blockers':['HeaderComplete and downstream migration','derive numeric tag-word read from preceding volatile initialization and preserve it to headerStart'],'build_overlay':'/var/tmp/kprog-tmp/formal35/lean','prerequisite_artifacts':'symlink overlay from formal34; HeaderViews freshly compiled from current source','parent_handoff':'/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal34/result.md','diff_review':'proof-only scope; actual row types, offsets, transition count and allocation rights retained; numeric read premise explicit; no new declarations'}
(out/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
rows=['# Producer header views migration','',summary,'',f'Proof commit: {proof}. Production +0/-0; library proof +{added}/-{removed}.','',boundary,'',
'HeaderViews compiles from current source. Ten public closure queries exclude sorryAx and Lean.ofReduceBool. The theorems retain the existing CC.externalFunctionsSem and CC.inlineAssemblySem semantic parameters, together with propext, Classical.choice and Quot.sound. No new axiom is declared.','',
'| Module | Result | Seconds | Peak PSS KiB |','| --- | --- | ---: | ---: |',f'| X86ProducerHeaderViews | pass | {compile_record["seconds"]:.2f} | {compile_record["peak_pss_kib"]:,} |','',
'One compiler, CPUs 16-19, 8 GiB PSS guard; no cutoff. The formal34 prerequisite artifact overlay was reused with HeaderViews freshly compiled. The first compile diagnosed a numeric-offset rewrite; the final compile passed. Source hashes, patches, commands and logs are retained.','',
'| Application | Before modules/declarations | After modules/declarations |','| --- | ---: | ---: |']
for app,v in bc.items():rows.append(f'| {app} | {v["modules"]}/{v["declarations"]} | {ac[app]["modules"]}/{ac[app]["declarations"]} |')
rows+=['','Counts are source inventory at the named commits. Full dependency compilation and the 1,317-query suite remain pending. Zero stock-verifier loads and timing runs.','',
'Focused diff review: one proof module, no new declarations; cache/ghost permissions, source/header separation, lifetime, frame and all header-pointer readbacks retained. The task prompt specifies the shared formal tree and private-index helper for this proof-only step.','',next_step,'','No external blocker. The remaining boundary is the initialization-prefix proof, followed by downstream compilation.','']
(out/'README.md').write_text('\n'.join(rows));(d/'result.md').write_text('\n'.join(rows)+f'\nReceipt: {out.relative_to(root)}/\n')
for name in ['run.py','PublicQueries.lean','compile.sh','compile-v2.sh','check-closure.sh','receipt.py','compile-v1.out','compile-v2.out','check-closure.out','proof-commit.out']:shutil.copyfile(d/name,out/name)
shutil.copytree(d/'logs',out/'logs',dirs_exist_ok=True)
print(json.dumps({'proof_commit':proof,'before_counts':bc,'after_counts':ac,'closure_queries':10,'receipt':str(out)}))
