from pathlib import Path
import subprocess,json,hashlib,shutil
repo=Path('/workspaces/repository');d=Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal27')
out=repo/'kprog/formal/results/m5-shared-tagword-return-20261203';out.mkdir(parents=True,exist_ok=True)
def git(*args): return subprocess.check_output(['git',*args],cwd=repo,text=True).strip()
proof=(d/'landed-proof-head.txt').read_text().strip();initial=(d/'start-head.txt').read_text().strip()
modules=['X86ReleaseReturn','X86ReleaseReturnCacheFrame']
deps=['X86CallFrameClearWord','X86CallFrameClear','X86CallFrameComplete','X86ReleaseByteComplete','X86ReleaseByteCompleteFrame','X86ReleaseOuterComplete','X86ReleaseOuterCacheFrame']
def counts_at(rev):
 prefix='kprog/formal/KProgFormal/ClightRefinement'
 paths=git('ls-tree','-r','--name-only',rev,'--',prefix).splitlines()
 lines=git('grep','-n','-E',r'^(private |protected |noncomputable )*(theorem|lemma)[[:space:]]',rev,'--',prefix).splitlines()
 result={}
 for app in ['Cilium','BCC','Katran','OTel','Tetragon','Tracee']:
  ps={p for p in paths if app in Path(p).name and p.endswith('.lean')}
  result[app]={'modules':len(ps),'declarations':sum(line.split(':',3)[1] in ps for line in lines)}
 return result
before=counts_at(initial);after=counts_at(proof)
compilers={m:json.loads((d/'logs'/(m+'-v2.json')).read_text()) for m in deps+modules}
for m,r in compilers.items():
 assert r['exit']==0 and not r['memory_cutoff']
 expected=hashlib.sha256(subprocess.check_output(['git','show',proof+':kprog/formal/KProgFormal/ClightRefinement/'+m+'.lean'],cwd=repo)).hexdigest()
 assert expected==r['source_hashes']['KProgFormal/ClightRefinement/'+m+'.lean']
query=json.loads((d/'logs/closure-v1.json').read_text());qlog=(d/'logs/closure-v1.log').read_text()
assert query['exit']==0 and qlog.count('depends on axioms:')==42
assert not any(t in qlog for t in ['sorryAx','Lean.ofReduceBool','error:'])
paths=['kprog/formal/KProgFormal/ClightRefinement/'+m+'.lean' for m in modules]
changes=git('diff','--numstat',proof+'^',proof,'--',*paths).splitlines()
added=sum(int(x.split()[0]) for x in changes);removed=sum(int(x.split()[1]) for x in changes)
next_step=('Migrate the producer View constructors in X86ProducerHeaderViews.lean and X86ProducerHeaderComplete.lean to binding+64, actual pointerOffset slots, Mint64 rights and initialized numeric shared tag-word readbacks. Thread Nonvolatile through callers of X86ReleaseReturn.execute/from_load and X86ReleaseReturnCacheFrame.execute/from_load; the general return API also needs tagSeparate, derivable from an existing Outside premise when available. Then apply the remaining 39 formal16 drafts with per-file applicability checks and run the full dependency scan and retained 1,317-query suite. Start from coordinator/cx/formal16/pending-shared-tagword.patch, library-readonly.py, topo-guarded-initial.py and direct-cache.json. Pointer-valued unsigned-long ADD remains at its imported boundary.')
receipt={'before_head':initial,'proof_commit':proof,'original_worktree_commit':(d/'proof-head.txt').read_text().strip(),
'before_counts':before,'after_counts':after,'count_kind':'application-specific source modules/theorem declarations; full dependency scan pending',
'production_lines':{'added':0,'removed':0},'library_proof_lines':{'added':added,'removed':removed},'migrated_modules':modules,'rebuilt_dependencies':deps,'compiler_receipts':compilers,'queries':query,'closure_query_count':42,'unique_theorems_queried':41,
'sorryAx':False,'Lean_ofReduceBool':False,'imported_semantic_axioms':['CC.externalFunctionsSem','CC.inlineAssemblySem'],
'full_scan_rerun':False,'retained_1317_query_suite_rerun':False,'stock_verifier_loads':0,'verification_tool_commit_used':None,'timing_runs':0,'complete_task':False,'completed_step':'Both release return modules compile against shared tag-word complete release contracts','next':next_step,'blockers':[]}
(out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
rows=['# Shared tag-word release return proofs','',
'Both return paths pass the actual final helper nonvolatile-target premise to the complete release proofs. The general return path carries explicit tag/cache separation. The cache-preserving path uses its existing Outside contract. All original return, free, architectural observation and cache frame conclusions remain.','',f'Proof commit: {proof}. Production +0/-0; library proof +{added}/-{removed}.','',
'Both changed modules and seven prerequisite modules compile from current source. Forty-two closure queries (41 unique theorems) pass without sorryAx or Lean.ofReduceBool. Existing CC.externalFunctionsSem and CC.inlineAssemblySem remain explicit in the closures. CPUs 16-19, one compiler, retained 8 GiB guard.','',
'| Module | Seconds | Peak PSS KiB |','| --- | ---: | ---: |']
for m in modules:
 r=compilers[m];rows.append(f'| {m} | {r["seconds"]:.2f} | {r["peak_pss_kib"]:,} |')
rows+=['','| Application | Before modules/declarations | After modules/declarations |','| --- | ---: | ---: |']
for app,v in before.items():rows.append(f'| {app} | {v["modules"]}/{v["declarations"]} | {after[app]["modules"]}/{after[app]["declarations"]} |')
rows+=['','Counts are source inventory at the named commits. Full dependency compilation and the retained 1,317-query suite remain pending. Zero stock-verifier loads and timing runs.','',
'Compilation used a task worktree artifact overlay. The first compile records a missing dependency in the initially empty overlay. The second uses links to existing dependencies, replacing each of nine target objects with a newly compiled local file. All attempts, source hashes, patches and closure output are retained. The first landing raced a concurrent shared receipt commit; the second landed and removed the worktree. No source conflict occurred.','',next_step,'','No external blocker. No task-owned compiler remains active.','']
(out/'README.md').write_text('\n'.join(rows))
(d/'result.md').write_text('\n'.join(rows)+f'\nReceipt: {out.relative_to(repo)}/\n')
for name in ['run.py','PublicQueries.lean','receipt.py','compile.sh','overlay.py','edit.py','proof-message.txt','land.out','land-v2.out','proof-commit.out']:shutil.copyfile(d/name,out/name)
(out/'logs').mkdir(exist_ok=True)
for p in (d/'logs').iterdir():
 if p.is_file():shutil.copyfile(p,out/'logs'/p.name)
print(json.dumps({'proof':proof,'before_counts':before,'after_counts':after,'proof_lines':[added,removed]}))
