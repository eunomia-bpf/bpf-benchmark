from pathlib import Path
import subprocess,json,hashlib,re,shutil
root=Path('/workspaces/repository'); d=Path(__file__).parent
out=root/'kprog/formal/results/m5-producer-header-complete-tagword-20261203'
out.mkdir(parents=True,exist_ok=True)
def git(*a):return subprocess.check_output(['git',*a],cwd=root,text=True).strip()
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
compile_record=json.loads((d/'logs/X86ProducerHeaderComplete-v2.json').read_text())
query_record=json.loads((d/'logs/closure.json').read_text())
for record in [compile_record,query_record]:
 assert record['exit']==0 and not record['memory_cutoff']
 for src,h in record['source_hashes'].items():
  src=Path(src);src=src if src.is_absolute() else root/'kprog/formal'/src
  assert hashlib.sha256(src.read_bytes()).hexdigest()==h
q=(d/'logs/closure.log').read_text()
assert q.count('depends on axioms')==12 and 'sorryAx' not in q and 'Lean.ofReduceBool' not in q
lines=git('show','--format=','--numstat',proof).splitlines();assert len(lines)==1
added,removed,_=lines[0].split('\t')
summary=('X86ProducerHeaderComplete now composes the actual 19-row header initializer (57 transitions), five context stores (15), and genuine bind loop/first label (7) into 79 internal transitions to the first PUSH call. The two exported theorems use the shared tag-word header at offset 64 and the six pointer offsets from X86CallFrameClearWord.pointerOffset. Context stores preserve View.words through source/header block separation; all cache views, context readbacks, permissions, lifetimes and frames remain proved.')
boundary=('The numeric shared-word read remains an explicit tagWord premise at headerStart. This step proves its preservation to firstCall; deriving it from the earlier volatile initializer remains open. No whole-producer initialization theorem is claimed.')
next_step=('Start at kprog/formal/KProgFormal/ClightRefinement/X86ProducerGhostSource.lean, X86ProducerGhostStore.lean and X86ProducerGhostInitialize.lean. They still describe twelve alternating byte-tag/null-pointer assignments and Fin 24 rows. Migrate them to the actual shared-word volatile initializer and Fin 19 source locals, derive a numeric Mint64 read for source row 8, and carry it through the provider/setup prefix to supply the explicit tagWord premise of HeaderViews and HeaderComplete. Then migrate downstream compositions, run the full dependency scan and the retained 1,317-query suite. Pointer-valued unsigned-long ADD stays at its imported boundary.')
record={'before_head':before,'proof_commit':proof,'production_commit':None,'production_lines':{'added':0,'removed':0},'proof_lines':{'added':int(added),'removed':int(removed)},'before_counts':bc,'after_counts':ac,'count_kind':'application-specific source modules/theorem declarations; not a full-build count','compiled_modules':['X86ProducerHeaderComplete'],'compiler_receipts':{'X86ProducerHeaderComplete':compile_record},'queries':query_record,'closure_query_count':12,'sorryAx':False,'Lean_ofReduceBool':False,'closure_axioms':['propext','Classical.choice','Quot.sound','CC.externalFunctionsSem','CC.inlineAssemblySem'],'new_axioms':0,'source_cut_boundary':boundary,'stock_verifier_loads':0,'verification_tool_commit_used':None,'timing_runs':0,'full_scan_rerun':False,'retained_1317_query_suite_rerun':False,'complete_task':False,'completed_step':'producer header completion migration with shared-word read preservation','next':next_step,'external_blockers':[],'remaining_proof_blockers':['derive numeric tag-word read from earlier volatile initializer and preserve to headerStart','downstream migration and full dependency scan'],'build_overlay':'/var/tmp/kprog-tmp/formal36/lean','prerequisite_artifacts':'formal35 artifact overlay; HeaderComplete freshly compiled from current source','parent_handoff':'/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal35/result.md','diff_review':'one proof module; no new declarations; +25/-17 proof lines; correct 57+15+7 composition; all prior frame/rights/readback conclusions retained for actual rows; numeric-read premise explicit'}
(out/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
rows=['# Producer header completion migration','',summary,'',f'Proof commit: {proof}. Production +0/-0; library proof +{added}/-{removed}.','',boundary,'','HeaderComplete compiles from current source. Twelve public closure queries exclude sorryAx and Lean.ofReduceBool. Existing semantic parameters CC.externalFunctionsSem and CC.inlineAssemblySem remain, together with propext, Classical.choice and Quot.sound. No new axiom is declared.','','| Module | Result | Seconds | Peak PSS KiB |','| --- | --- | ---: | ---: |',f'| X86ProducerHeaderComplete | pass | {compile_record["seconds"]:.2f} | {compile_record["peak_pss_kib"]:,} |','','One compiler on CPUs 16-19 with the inherited 8 GiB PSS guard; no cutoff. The first compile exposed Unicode transport corruption; the corrected transport passed. The formal35 prerequisite artifact overlay was reused and HeaderComplete was freshly compiled. Source hashes, patches, commands and logs are retained.','','| Application | Before modules/declarations | After modules/declarations |','| --- | ---: | ---: |']
for app,v in bc.items():rows.append(f'| {app} | {v["modules"]}/{v["declarations"]} | {ac[app]["modules"]}/{ac[app]["declarations"]} |')
rows+=['','Counts are source inventory at the named commits. Full dependency compilation and the 1,317-query suite remain pending. Zero stock-verifier loads and timing runs.','','Focused diff review: one proof module, no new declarations, +25/-17 proof lines; all readback, frame, rights and lifetime conclusions remain for the actual rows. The task prompt specifies the shared formal tree and private-index helper.','',next_step,'','No external blocker. The initialization-prefix proof and downstream compilation remain.','']
(out/'README.md').write_text('\n'.join(rows))
(d/'result.md').write_text('\n'.join(rows)+f'\nReceipt: {out.relative_to(root)}/\n')
for name in ['run.py','PublicQueries.lean','compile.sh','compile-v2.sh','check-closure.sh','receipt.py','compile-v1.out','compile-v2.out','check-closure.out','proof-commit.out']:
 shutil.copyfile(d/name,out/name)
shutil.copytree(d/'logs',out/'logs',dirs_exist_ok=True)
print(json.dumps({'proof_commit':proof,'before_counts':bc,'after_counts':ac,'closure_queries':12,'receipt':str(out)}))
