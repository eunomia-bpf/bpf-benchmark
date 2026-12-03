from pathlib import Path
import hashlib,json,re,subprocess
root=Path('/workspaces/repository');d=Path(__file__).resolve().parent

def git(*args):return subprocess.check_output(['git',*args],cwd=root,text=True).strip()
before=(d/'baseline.txt').read_text().strip()
commits=[(d/n).read_text().strip() for n in ['current-commit.txt','execution-commit.txt']]
after=commits[-1]
modules=['X86ProducerPushMetadataCurrent','X86ProducerPushMetadataExecute','X86ProducerPushMetadataPrefix','X86ProducerPushStorageSetup','X86ProducerEffectiveWidth']
paths=['kprog/formal/KProgFormal/ClightRefinement/'+m+'.lean' for m in modules]
labels=['v2','v2','v2','final','final']
attempts=[{'label':p.stem,**json.loads(p.read_text())} for p in sorted((d/'logs').glob('*.json'))]
for m,label in zip(modules,labels):
 r=next(x for x in attempts if x['label']==m+'-'+label)
 p='kprog/formal/KProgFormal/ClightRefinement/'+m+'.lean'
 assert r['exit']==0 and not r['memory_cutoff']
 assert r['source_hashes'][p.removeprefix('kprog/formal/')]==hashlib.sha256((root/p).read_bytes()).hexdigest()
 assert git('show',after+':'+p)==(root/p).read_text().strip()
queries=re.findall(r'^#check (\S+)',(d/'PublicQueries.lean').read_text(),re.M)
log=(d/'logs/final-public-closure.log').read_text()
r=next(x for x in attempts if x['label']=='final-public-closure')
assert r['exit']==0 and not r['memory_cutoff']
assert r['source_hashes']['results/'+d.name+'/PublicQueries.lean']==hashlib.sha256((d/'PublicQueries.lean').read_bytes()).hexdigest()
assert not any(x in log for x in ['sorryAx','Lean.ofReduceBool','error:'])
for q in queries:assert "'"+q+"' depends on axioms:" in log or "'"+q+"' does not depend on any axioms" in log
(d/'query-names.json').write_text(json.dumps(queries,indent=2)+'\n')
prior=json.loads((root/'kprog/formal/results/m5-producer-push-providers-20261203/counts.json').read_text())
def tree(c):return {p:h for h,p in [line.split(' ',1) for line in git('ls-tree','-r','--format=%(objectname) %(path)',c,'--','kprog/formal/KProgFormal/ClightRefinement').splitlines()]}
trees={c:tree(c) for c in [before,after]};counts={};manifests={}
for app,entries in prior['source_manifest'].items():
 selected={c:{p:h for p,h in t.items() if app.lower() in Path(p).stem.lower() and p.endswith('.lean')} for c,t in trees.items()}
 assert selected[before]==selected[after]=={p:h for h,p in entries}
 n=sum(len(re.findall(r'^(?:(?:private|protected) )?(?:theorem|lemma)\s+',git('show',after+':'+p),re.M)) for p in selected[after])
 counts[app]={'modules':len(selected[after]),'declarations':n};assert counts[app]==prior['after'][app]
 manifests[app]={'source_blob_count':len(selected[after]),'manifest_sha256':hashlib.sha256(json.dumps(sorted(selected[after].items())).encode()).hexdigest()}
(d/'counts.json').write_text(json.dumps({'before_commit':before,'after_commit':after,'scope':prior['scope'],'before':counts,'after':counts,'identical_application_blobs':True,'source_manifest_reference':'kprog/formal/results/m5-producer-push-providers-20261203/counts.json','verified_manifests':manifests},indent=2)+'\n')
assert set(git('diff','--name-only',commits[0]+'^',commits[0]).splitlines())=={paths[0]}
assert set(git('diff','--name-only',commits[1]+'^',commits[1]).splitlines())==set(paths[1:])
(d/'source.patch').write_bytes(subprocess.check_output(['git','diff',before,after,'--',*paths],cwd=root))
stats=[line.split('\t') for c in commits for line in git('diff','--numstat',c+'^',c).splitlines()]
added=sum(int(a) for a,b,p in stats);removed=sum(int(b) for a,b,p in stats)
verify=git('rev-parse',after+':kprog/verify');assert verify==git('rev-parse',before+':kprog/verify')
summary={'baseline':before,'proof_commits':commits,'proof_lines_added':added,'proof_lines_removed':removed,'runtime_production_lines_changed':0,'current_source_compiled_modules':modules,'public_theorem_query_pairs':len(queries),'forbidden_closure_axioms':[],'full_scan_run':False,'previous_full_scan_blocked_modules':353,'full_1317_query_suite_run':False,'next_module':'X86ProducerPushStorageSelect','verify_tree':verify,'verifier_loads':0,'timing_runs':0,'attempts':attempts}
(d/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
table='\n'.join('| '+app+' | '+str(v['modules'])+'/'+str(v['declarations'])+' | '+str(v['modules'])+'/'+str(v['declarations'])+' |' for app,v in counts.items())
runs='\n'.join('| '+x['label']+' | '+str(x['exit'])+' | '+format(x['seconds'],'.2f')+' | '+str(x['peak_pss_kib'])+' |' for x in attempts)
report=f'''# Producer PUSH shared-word metadata continuation

Baseline: {before}.
Proof commits: {', '.join(commits)}.
Five current-source providers compile: {', '.join(modules)}.
Proof delta +{added}/-{removed}; runtime production lines changed: 0.

MetadataCurrent preserves header/cache/GPR/caller frames across the Mint64 store in source row 8 and the slot5 pointer store in source row 7. Every ghost slot obtains its numeric word witness from the real shared-word store and the pointer-store frame.

MetadataExecute derives the actual zero-word read from ready.shared_word, the function-entry allocation frame, and the RSP store's unrelated-block frame. It supplies existing nonvolatile-block evidence and composes the actual volatile load/stores with CC.Star. The metadata prefix retains the masked Mint64 readback, the exact source temporaries, and the original trace. StorageSetup uses current source temporaries 232/233. EffectiveWidth and the dependent proof definitions are marked noncomputable to match imported source definitions. The proof introduces no extra caller assumption. Pointer-valued unsigned-long ADD remains at its imported boundary.

All {len(queries)} public theorem type/axiom query pairs pass with neither sorryAx nor Lean.ofReduceBool in their closures. Each rebuilt provider's successful invocation records the final source hash. Invocations use CPUs 16-19, -j2 and the inherited 8 GiB summed-PSS guard. Logs, invocation receipts, starting tracked diffs, and the source patch are retained here. Diff inspection and git diff --check pass.

| Invocation | Exit | Seconds | Peak PSS KiB |
| --- | ---: | ---: | ---: |
{runs}

| Application | Before modules/declarations | After modules/declarations |
| --- | ---: | ---: |
{table}

The counts inventory application-named ClightRefinement source modules and theorem/lemma declarations. counts.json compares committed application source blobs and recomputes declarations. Retained dependency artifacts supply imports. The full dependency scan and the 1,317-query suite remain pending. The previous full-scan observation was 353 blocked modules. Verifier loads: 0; timing runs: 0. Verification-tool tree: {verify}.

## Exact next step

Migrate X86ProducerPushStorageSelect.lean, starting from logs/X86ProducerPushStorageSelect-final.log and the current X86ProducerPushStorageSource.lean. The retained attempt reports noncomputable dependencies, two certificate paths with no executable successor, stale output temporary assertions, and the first widthCall source identity mismatch. Reconcile firstStart, secondStart, cache_inputs and the two width-call return identifiers with the current source; retain the real branches and CC.Step2 semantics. MetadataExecute and MetadataPrefix are already migrated and kernel checked.

Then follow the provider order at kprog/formal/results/m5-producer-push-read-chain-20261203/provider-order.json from PushCacheAddress onward, followed by HeaderReady/SubResources and SubAllocated/SubReadSite, the full dependency scan, and PublicQueries-final-source2.lean.

Start from this receipt's compile.sh, run.py, setup-overlay.py, source.patch, PublicQueries.lean, and /var/tmp/kprog-tmp/formal67/lean. Prepend the next overlay ahead of formal67 and change setup-overlay.py's old path to formal67. Unlink only the individual output symlink of a module being rebuilt. This session ends after the five-provider metadata continuation step. No external blocker.
'''
(d/'README.md').write_text(report)
Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal67/result.md').write_text(report)
print(json.dumps({'proof_commits':commits,'proof_delta':[added,removed],'compiled_modules':len(modules),'public_query_pairs':len(queries),'counts':counts,'attempts':len(attempts)}))
