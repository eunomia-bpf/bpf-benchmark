from pathlib import Path
import subprocess,json,hashlib,shutil
repo=Path('/workspaces/repository'); d=Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal26')
out=repo/'kprog/formal/results/m5-shared-tagword-release-20261203'; out.mkdir(parents=True,exist_ok=True)
def git(*args):return subprocess.check_output(['git',*args],cwd=repo,text=True).strip()
proof=(d/'landed-proof-head.txt').read_text().strip(); initial=(d/'start-head.txt').read_text().strip()
modules=['X86ReleaseByteComplete','X86ReleaseByteCompleteFrame','X86ReleaseOuterComplete','X86ReleaseOuterCacheFrame']
paths=['kprog/formal/KProgFormal/ClightRefinement/'+m+'.lean' for m in modules]
def counts_at(rev):
 prefix='kprog/formal/KProgFormal/ClightRefinement'
 paths=git('ls-tree','-r','--name-only',rev,'--',prefix).splitlines()
 lines=git('grep','-n','-E',r'^(private |protected |noncomputable )*(theorem|lemma)[[:space:]]',rev,'--',prefix).splitlines()
 result={}
 for app in ['Cilium','BCC','Katran','OTel','Tetragon','Tracee']:
  ps={p for p in paths if app in Path(p).name and p.endswith('.lean')}
  result[app]={'modules':len(ps),'declarations':sum(line.split(':',3)[1] in ps for line in lines)}
 return result
before=counts_at(initial); after=counts_at(proof)
compilers={m:json.loads((d/'logs'/(m+'-v2.json')).read_text()) for m in modules}
for m in modules:
 assert compilers[m]['exit']==0
 expected=hashlib.sha256(subprocess.check_output(['git','show',proof+':kprog/formal/KProgFormal/ClightRefinement/'+m+'.lean'],cwd=repo)).hexdigest()
 assert expected==compilers[m]['source_hashes']['KProgFormal/ClightRefinement/'+m+'.lean']
query=json.loads((d/'logs/closure-v1.json').read_text()); qlog=(d/'logs/closure-v1.log').read_text()
assert query['exit']==0 and qlog.count('depends on axioms:')==36
assert not any(t in qlog for t in ['sorryAx','Lean.ofReduceBool','error:'])
changes=git('diff','--numstat',proof+'^',proof,'--',*paths).splitlines()
added=sum(int(x.split()[0]) for x in changes); removed=sum(int(x.split()[1]) for x in changes)
next_step=('Migrate X86ReleaseReturn.lean and X86ReleaseReturnCacheFrame.lean to thread X86CallFrameComplete.Nonvolatile through their calls to the outer all_offsets theorems. X86ReleaseReturn also needs tagSeparate (the shared tag block differs from the cache block); derive it from an existing Outside premise when available. Then migrate the producer View constructors in X86ProducerHeaderViews.lean and X86ProducerHeaderComplete.lean to binding+64, actual pointerOffset slots, Mint64 rights and initialized numeric shared tag-word readbacks. Apply the remaining 39 formal16 drafts with per-file applicability checks, then run the full dependency scan and retained 1,317-query suite. Drafts and scan drivers: coordinator/cx/formal16/pending-shared-tagword.patch, library-readonly.py, topo-guarded-initial.py and direct-cache.json. Two byte-completion drafts are landed in this step. Pointer-valued unsigned-long ADD remains at its imported boundary.')
receipt={'before_head':initial,'proof_commit':proof,'original_worktree_commit':(d/'proof-head.txt').read_text().strip(),
'before_counts':before,'after_counts':after,'count_kind':'application-specific source modules/theorem declarations; full dependency scan pending',
'production_lines':{'added':0,'removed':0},'library_proof_lines':{'added':added,'removed':removed},
'migrated_modules':modules,'compiler_receipts':compilers,'queries':query,'closure_query_count':36,'unique_theorems_queried':35,
'sorryAx':False,'Lean_ofReduceBool':False,'imported_semantic_axioms':['CC.externalFunctionsSem','CC.inlineAssemblySem'],
'full_scan_rerun':False,'retained_1317_query_suite_rerun':False,'stock_verifier_loads':0,'verification_tool_commit_used':None,'timing_runs':0,
'complete_task':False,'completed_step':'Both outer release modules compile with shared tag-word clearing and actual byte source arms',
'next':next_step,'blockers':[]}
(out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
rows=['# Shared tag-word complete release proofs','',
'X86ReleaseOuterComplete and X86ReleaseOuterCacheFrame compose the actual final frame-helper CC.Star result. Their interfaces carry nonvolatile target premises. Shared tag-word numeric readbacks survive each cache write using explicit tag/cache separation; the cache-preserving proof derives it from its existing Outside footprint. Both byte-completion statements name the actual byte source arm, applying two retained formal16 drafts.','',
f'Proof commit: {proof}. Production +0/-0; library proof +{added}/-{removed}.','',
'All four changed modules compile. Thirty-six closure queries (35 unique theorems) pass without sorryAx or Lean.ofReduceBool. Existing CC.externalFunctionsSem and CC.inlineAssemblySem remain in the closures. CPUs 16-19, one compiler, retained 8 GiB guard.','',
'| Module | Seconds | Peak PSS KiB |','| --- | ---: | ---: |']
for m,r in compilers.items():rows.append(f'| {m} | {r["seconds"]:.2f} | {r["peak_pss_kib"]:,} |')
rows+=['','| Application | Before modules/declarations | After modules/declarations |','| --- | ---: | ---: |']
for app,v in before.items():rows.append(f'| {app} | {v["modules"]}/{v["declarations"]} | {after[app]["modules"]}/{after[app]["declarations"]} |')
rows+=['','Counts are source inventory at the named commits. The full dependency scan and retained 1,317-query suite remain pending. Zero stock-verifier loads and timing runs.','',
'Compilation used a task worktree artifact overlay. ClearWord, Clear and Complete were compiled from current source first. The first outer compilation records the older byte-completion source-arm mismatch; the second compiled both migrated byte completions before both outer modules. The closure queries used those new local artifacts. All attempts and source patches are retained. The proof commit was landed and the worktree removed. run.py records the former build root for provenance.','',next_step,'','No external blocker. No task-owned compiler remains active.','']
(out/'README.md').write_text('\n'.join(rows))
(d/'result.md').write_text('\n'.join(rows)+f'\nReceipt: {out.relative_to(repo)}/\n')
for name in ['run.py','PublicQueries.lean','receipt.py','compile.sh','compile-v2.sh','edit.py','proof-message.txt','land.out']:shutil.copyfile(d/name,out/name)
(out/'logs').mkdir(exist_ok=True)
for p in (d/'logs').iterdir():
 if p.is_file():shutil.copyfile(p,out/'logs'/p.name)
print(json.dumps({'proof':proof,'before_counts':before,'after_counts':after,'proof_lines':[added,removed]}))
