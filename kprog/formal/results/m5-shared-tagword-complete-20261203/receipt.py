from pathlib import Path
import subprocess,json,hashlib,shutil
repo=Path('/workspaces/repository'); d=Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal25')
out=repo/'kprog/formal/results/m5-shared-tagword-complete-20261203'; out.mkdir(parents=True,exist_ok=True)
source='kprog/formal/KProgFormal/ClightRefinement/X86CallFrameComplete.lean'
def git(*args):return subprocess.check_output(['git',*args],cwd=repo,text=True).strip()
proof=git('log','-1','--format=%H','--',source); initial=(d/'start-head.txt').read_text().strip()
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
compiler=json.loads((d/'logs/complete-final.json').read_text()); query=json.loads((d/'logs/closure-final.json').read_text())
sourcehash=hashlib.sha256(subprocess.check_output(['git','show',proof+':'+source],cwd=repo)).hexdigest()
assert compiler['exit']==query['exit']==0
assert sourcehash==compiler['source_hashes']['KProgFormal/ClightRefinement/X86CallFrameComplete.lean']
qlog=(d/'logs/closure-final.log').read_text()
assert qlog.count('depends on axioms:')==26 and not any(t in qlog for t in ['sorryAx','Lean.ofReduceBool','error:'])
stat=git('diff','--numstat',proof+'^',proof,'--',source).split()
next_step=('Migrate the direct consumers X86ReleaseOuterComplete.lean and X86ReleaseOuterCacheFrame.lean to the new X86CallFrameComplete.Nonvolatile premise and CC.Star results; update the producer/header View constructors for binding+64, Mint64 writable rights and numeric word readbacks. Start from X86CallFrameComplete.lean and X86ProducerHeaderComplete.lean. Then apply the retained 41 formal16 drafts and run the full dependency scan plus 1,317 closure queries. The drafts and scan drivers remain at coordinator/cx/formal16/pending-shared-tagword.patch, library-readonly.py, topo-guarded-initial.py and direct-cache.json. Pointer-valued unsigned-long ADD remains at its imported boundary.')
receipt={'before_head':initial,'proof_commit':proof,'before_counts':before,'after_counts':after,
'count_kind':'application-specific source modules/theorem declarations, not a new full-library build',
'production_lines':{'added':0,'removed':0},'library_proof_lines':{'added':int(stat[0]),'removed':int(stat[1])},
'migrated_modules':['KProgFormal.ClightRefinement.X86CallFrameComplete'],
'compiler':compiler,'queries':query,'closure_query_count':26,'unique_theorems_queried':25,
'sorryAx':False,'Lean_ofReduceBool':False,'imported_semantic_axioms':['CC.externalFunctionsSem','CC.inlineAssemblySem'],
'source_sha256':sourcehash,'full_scan_rerun':False,'retained_1317_query_suite_rerun':False,
'stock_verifier_loads':0,'timing_runs':0,'complete_task':False,'next':next_step,'blockers':[]}
(out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
for name in ['run.py','PublicQueries.lean','receipt.py','land.out']:shutil.copyfile(d/name,out/name)
(out/'logs').mkdir(exist_ok=True)
for p in (d/'logs').iterdir():
 if p.is_file():shutil.copyfile(p,out/'logs'/p.name)
rows=['# Complete shared tag-word call-frame clearing','',
'X86CallFrameComplete now composes all six original guarded clearing stages, helper entry and return, and caller restoration using CC.Star over CC.Step2. View reads the shared tag-word pointer at binding+64 and each real pointerOffset. Mint64 writable rights and numeric word readbacks survive each stage. Equality of the shared header read derives equality of all tag locations. Nonvolatile premises expose the ordinary-memory branch of the volatile builtins. Permissions, nextblock, ready temporaries and outside-target memory framing are retained.','',
f'Proof commit: {proof}. Production +0/-0; library proof +{stat[0]}/-{stat[1]}.','',
f'The migrated module compiles in {compiler["seconds"]:.2f} seconds with peak PSS {compiler["peak_pss_kib"]:,} KiB. Twenty-six closure queries (25 unique theorems), including body, call, from_site and after_last, pass without sorryAx or Lean.ofReduceBool. Existing CC.externalFunctionsSem and CC.inlineAssemblySem remain in the closures. CPUs 16-19, one compiler, existing 8 GiB guard.','',
'| Application | Before modules/declarations | After modules/declarations |','| --- | ---: | ---: |']
for app,v in before.items():rows.append(f'| {app} | {v["modules"]}/{v["declarations"]} | {after[app]["modules"]}/{after[app]["declarations"]} |')
rows+=['','Counts are source inventory at the named commits. The full dependency scan and retained 1,317-query suite remain pending. Zero stock-verifier loads and timing runs.','',
'Compilation used an isolated worktree artifact overlay. The initial log records the older shared Clear artifact interface. The second build compiled ClearWord, Clear and Complete in dependency order from current source; the final build and closure queries used those new local artifacts. Every attempt is retained. The worktree was landed and removed. run.py records the former build root for provenance.','',next_step,'','No external blocker. No task-owned compiler remains active.','']
(out/'README.md').write_text('\n'.join(rows))
(d/'result.md').write_text('\n'.join(rows)+f'\nReceipt: {out.relative_to(repo)}/\n')
(d/'landed-proof-head.txt').write_text(proof+'\n')
print(json.dumps({'proof':proof,'before_counts':before,'after_counts':after,'proof_lines':stat[:2]}))
