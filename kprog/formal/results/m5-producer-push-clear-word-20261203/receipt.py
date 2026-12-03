from pathlib import Path
import hashlib,json,re,subprocess
root=Path('/workspaces/repository');d=Path(__file__).resolve().parent

def git(*args): return subprocess.check_output(['git',*args],cwd=root,text=True).strip()
before=(d/'baseline.txt').read_text().strip();after=(d/'proof-commit.txt').read_text().strip()
modules=['X86ProducerPushMetadataClearWord','X86ProducerPushMetadataClear']
paths=['kprog/formal/KProgFormal/ClightRefinement/'+m+'.lean' for m in modules]
assert set(git('diff','--name-only',after+'^',after).splitlines())==set(paths)
attempts=[{'label':p.stem,**json.loads(p.read_text())} for p in sorted((d/'logs').glob('*.json'))]
for m in modules:
 p='kprog/formal/KProgFormal/ClightRefinement/'+m+'.lean'
 r=next(x for x in attempts if x['label']==m+'-final')
 assert r['exit']==0 and not r['memory_cutoff']
 assert r['source_hashes'][p.removeprefix('kprog/formal/')]==hashlib.sha256((root/p).read_bytes()).hexdigest()
 assert git('show',after+':'+p)==(root/p).read_text().strip()
queries=re.findall(r'^#check (\S+)',(d/'PublicQueries.lean').read_text(),re.M)
log=(d/'logs/public-closure.log').read_text()
assert next(x for x in attempts if x['label']=='public-closure')['exit']==0
assert not any(n in log for n in ['sorryAx','Lean.ofReduceBool','error:'])
for n in queries: assert "'"+n+"' depends on axioms:" in log or "'"+n+"' does not depend on any axioms" in log
(d/'query-names.json').write_text(json.dumps(queries,indent=2)+'\n')
prior=json.loads((root/'kprog/formal/results/m5-producer-push-providers-20261203/counts.json').read_text())
def tree(c): return {p:h for h,p in [line.split(' ',1) for line in git('ls-tree','-r','--format=%(objectname) %(path)',c,'--','kprog/formal/KProgFormal/ClightRefinement').splitlines()]}
trees={c:tree(c) for c in [before,after]}; counts={}; manifests={}
for app,entries in prior['source_manifest'].items():
 selected={c:{p:h for p,h in t.items() if app.lower() in Path(p).stem.lower() and p.endswith('.lean')} for c,t in trees.items()}
 assert selected[before]==selected[after]=={p:h for h,p in entries}
 count=sum(len(re.findall(r'^(?:(?:private|protected) )?(?:theorem|lemma)\s+',git('show',after+':'+p),re.M)) for p in selected[after])
 counts[app]={'modules':len(selected[after]),'declarations':count}
 assert counts[app]==prior['after'][app]
 manifests[app]={'source_blob_count':len(selected[after]),'manifest_sha256':hashlib.sha256(json.dumps(sorted(selected[after].items())).encode()).hexdigest()}
(d/'counts.json').write_text(json.dumps({'before_commit':before,'after_commit':after,'scope':prior['scope'],'before':counts,'after':counts,'identical_application_blobs':True,'source_manifest_reference':'kprog/formal/results/m5-producer-push-providers-20261203/counts.json','verified_manifests':manifests},indent=2)+'\n')
verify=git('rev-parse',after+':kprog/verify');assert verify==git('rev-parse',before+':kprog/verify')
(d/'source.patch').write_bytes(subprocess.check_output(['git','diff',after+'^',after,'--',*paths],cwd=root))
stat=[line.split('\t') for line in git('diff','--numstat',after+'^',after,'--',*paths).splitlines()]
added=sum(int(a) for a,b,p in stat);removed=sum(int(b) for a,b,p in stat)
summary={'baseline':before,'proof_commit':after,'proof_lines_added':added,'proof_lines_removed':removed,'runtime_production_lines_changed':0,'current_source_compiled_modules':modules,'public_theorem_query_pairs':len(queries),'forbidden_closure_axioms':[],'full_scan_run':False,'previous_full_scan_blocked_modules':353,'full_1317_query_suite_run':False,'next_module':'X86ProducerPushMetadataCurrent','verify_tree':verify,'verifier_loads':0,'timing_runs':0,'attempts':attempts}
(d/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
table='\n'.join('| '+app+' | '+str(v['modules'])+'/'+str(v['declarations'])+' | '+str(v['modules'])+'/'+str(v['declarations'])+' |' for app,v in counts.items())
runs='\n'.join('| '+x['label']+' | '+str(x['exit'])+' | '+format(x['seconds'],'.2f')+' | '+str(x['peak_pss_kib'])+' |' for x in attempts)
report=f'''# PUSH shared tag-word clearing execution

Proof commit: {after}. Baseline: {before}.

Two current-source providers compile: {', '.join(modules)}. Proof delta +{added}/-{removed}; runtime production lines changed: 0.

ClearWord composes all nine actual PUSH commands and both nested loops. The source reads the shared-word pointer at byte 64, loads its volatile Mint64 value, copies/masks/inserts zero into the slot5 four-bit field, rereads the pointer, stores the updated word, reads the slot5 value pointer at byte 56, and stores the volatile null pointer. Exact source temporary writes remain in the final environment.

Clear.execute constructs both stores from writable rights and exposes CC.Star of CC.Step2 for the real source. Its conclusions retain the masked word and null readbacks, access permissions, nextblock and unrelated-block load frame. Clear.stable retains the binding, source index, source width and saved PUSH input. The volatile builtin execution states their nonvolatile backing-block premises. All {len(queries)} public theorem type/axiom query pairs pass with neither sorryAx nor Lean.ofReduceBool in their closures. Existing imported semantic boundaries, including pointer-valued unsigned-long ADD, remain.

Invocations use CPUs 16-19 and -j2 under the inherited 8 GiB summed-PSS guard. Each attempt retains its log, source hashes and starting tracked diff. The committed source.patch includes the new proof provider. The inspection establishes that the PUSH and call-frame clearing source statements differ; the provider specializes the existing call-frame composition to the actual PUSH identifiers.

| Invocation | Exit | Seconds | Peak PSS KiB |
| --- | ---: | ---: | ---: |
{runs}

| Application | Before modules/declarations | After modules/declarations |
| --- | ---: | ---: |
{table}

These counts inventory application-named ClightRefinement source modules and theorem/lemma declarations, independent of dependency-build coverage. counts.json compares committed source blobs and recomputes declarations. Retained dependency artifacts supply imports; the full dependency scan and 1,317-query suite remain pending. The previous full-scan observation was 353 blocked modules. Verifier loads: 0. Timing runs: 0. Verification-tool tree: {verify}.

## Exact next step

Migrate X86ProducerPushMetadataCurrent.lean. logs/X86ProducerPushMetadataCurrent-next-boundary.log records four errors: its source-12 tag block disagrees with the shared tag place, and its ghost View constructor supplies four fields where the current View has five, including words. Update preserve to the current shared-word store and slot5 pointer place, preserving caller/header/cache/GPR frames and constructing the numeric word witness for every shared-tag slot from the real masked-word store and pointer-store frame.

Then migrate MetadataExecute to extract the actual shared word from result.ghost_view.words, thread it through temps and Clear.execute, supply the existing nonvolatile backing-block evidence, and compose CC.Star rather than the old 13-step InternalRun. Continue MetadataPrefix, StorageSetup and the rest of the PUSH provider order at kprog/formal/results/m5-producer-push-read-chain-20261203/provider-order.json, then HeaderReady/SubResources and SubAllocated/SubReadSite before the full dependency scan and PublicQueries-final-source2.lean.

Start from this receipt's run.py, compile.sh, setup-overlay.py, source.patch, PublicQueries.lean, next-boundary log, the two committed clearing providers, and /var/tmp/kprog-tmp/formal66/lean. Prepend the next overlay ahead of formal66 and change setup-overlay.py's old path to formal66. Unlink only each rebuilt module's individual output symlink. No external blocker. This session ends after the two-provider clearing execution step.
'''
(d/'README.md').write_text(report)
Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal66/result.md').write_text(report)
print(json.dumps({'proof_commit':after,'proof_delta':[added,removed],'compiled_modules':len(modules),'public_query_pairs':len(queries),'counts':counts,'attempts':len(attempts)}))
