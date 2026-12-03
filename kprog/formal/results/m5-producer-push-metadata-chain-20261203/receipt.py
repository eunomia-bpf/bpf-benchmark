from pathlib import Path
import hashlib,json,re,subprocess
root=Path('/workspaces/repository');d=Path(__file__).resolve().parent
def git(*args):return subprocess.check_output(['git',*args],cwd=root,text=True).strip()
before=(d/'baseline.txt').read_text().strip();after=(d/'proof-commit.txt').read_text().strip()
labels={'X86ProducerPushMetadataSelect':'migrated','X86ProducerPushMetadataClearSource':'shared-word','X86ProducerPushMetadataClearAddress':'explicit-address'}
paths=['kprog/formal/KProgFormal/ClightRefinement/'+m+'.lean' for m in labels]
assert set(git('diff','--name-only',after+'^',after).splitlines())==set(paths)
attempts=[{'label':p.stem,**json.loads(p.read_text())} for p in sorted((d/'logs').glob('*.json'))]
for m,label in labels.items():
 p='kprog/formal/KProgFormal/ClightRefinement/'+m+'.lean'
 r=next(x for x in attempts if x['label']==m+'-'+label)
 assert r['exit']==0 and not r['memory_cutoff']
 assert r['source_hashes'][p.removeprefix('kprog/formal/')]==hashlib.sha256((root/p).read_bytes()).hexdigest()
 assert git('show',after+':'+p)==(root/p).read_text().strip()
queries=json.loads((d/'query-names.json').read_text())
r=next(x for x in attempts if x['label']=='public-closure')
assert r['exit']==0 and not r['memory_cutoff']
log=(d/'logs/public-closure.log').read_text()
assert not any(n in log for n in ['sorryAx','Lean.ofReduceBool','error:'])
for n in queries:assert "'"+n+"' depends on axioms:" in log or "'"+n+"' does not depend on any axioms" in log
prior=json.loads((root/'kprog/formal/results/m5-producer-push-providers-20261203/counts.json').read_text())
def tree(c):return {p:h for h,p in [line.split(' ',1) for line in git('ls-tree','-r','--format=%(objectname) %(path)',c,'--','kprog/formal/KProgFormal/ClightRefinement').splitlines()]}
trees={c:tree(c) for c in [before,after]};counts={};manifests={}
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
summary={'baseline':before,'proof_commit':after,'proof_lines_added':added,'proof_lines_removed':removed,'runtime_production_lines_changed':0,'current_source_compiled_modules':list(labels),'public_theorem_query_pairs':len(queries),'forbidden_closure_axioms':[],'full_scan_run':False,'previous_full_scan_blocked_modules':353,'full_1317_query_suite_run':False,'next_module':'X86ProducerPushMetadataClear','verify_tree':verify,'verifier_loads':0,'timing_runs':0,'attempts':attempts}
(d/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
table='\n'.join('| '+app+' | '+str(v['modules'])+'/'+str(v['declarations'])+' | '+str(v['modules'])+'/'+str(v['declarations'])+' |' for app,v in counts.items())
runs='\n'.join('| '+x['label']+' | '+str(x['exit'])+' | '+format(x['seconds'],'.2f')+' | '+str(x['peak_pss_kib'])+' |' for x in attempts)
report=f'''# PUSH metadata selection and clearing source/address migration

Proof commit: {after}. Baseline: {before}.

Three current-source providers compile: {', '.join(labels)}. Proof delta +{added}/-{removed}; runtime production lines changed: 0.

MetadataSelect preserves its source-execution certificate, both preparation statements, six selection decisions, source continuation and original inputs. Its source-dependent definitions are noncomputable.

ClearSource extracts all nine primitive commands from the actual selected slot5 source. Kernel-checked equations preserve both original loops, the shared-word pointer reads, volatile Mint64 load/store, numeric word operations and volatile null pointer store. Current identifiers are 236 (read word pointer), 23 (loaded word), ___x86_nb_w__5 (working word), 235 (write word pointer), and 234 (value pointer).

ClearAddress derives current loads at binding byte 64 (shared tag-word pointer) and byte 56 (slot5 value pointer), using value stride 8 and pointer-field offset 0. It reuses the checked CallFrameClearWord layout lemmas.

All {len(queries)} public theorem type/axiom query pairs pass with neither sorryAx nor Lean.ofReduceBool in their closures. Imports retain their existing semantic boundaries, including pointer-valued unsigned-long ADD. Retained dependency artifacts supply imports and do not establish current-source compilation of every dependency.

Invocations use CPUs 16-19 and -j2 under the inherited 8 GiB summed-PSS guard. Every attempt, source hash and starting patch is retained. An initial source-inspection command reports unsupported pp.maxDepth; the subsequent compact command inspection succeeds.

| Invocation | Exit | Seconds | Peak PSS KiB |
| --- | ---: | ---: | ---: |
{runs}

| Application | Before modules/declarations | After modules/declarations |
| --- | ---: | ---: |
{table}

These application counts inventory application-named ClightRefinement source modules and theorem/lemma declarations, independent of dependency-build coverage. counts.json compares committed source blobs and recomputes declarations. Full dependency scan and the 1,317-query suite remain pending; 353 blocked modules is the previous full-scan observation. Verifier loads: 0. Timing runs: 0. Verification-tool tree: {verify}.

## Exact next step

Migrate kprog/formal/KProgFormal/ClightRefinement/X86ProducerPushMetadataClear.lean against ClearSource.command and ClearAddress.tag_value/pointer_value. Its current theorem still specifies the old byte-tag Mint8unsigned store, bytes 96/104, old temporaries and 13 transitions. Preserve the nine actual commands and both loops: read shared word pointer at byte 64, volatile Mint64 load, copy/mask/zero-insert, reread pointer, volatile Mint64 store, read slot5 pointer at byte 56, volatile Mint64 null store. Use X86CallFrameClearWord.lean as the semantic composition reference, retaining the shared word and its four-bit slot5 mask.

Then thread the updated word contract through MetadataCurrent, Execute, Prefix, StorageSetup and the rest of the PUSH chain. Provider order: kprog/formal/results/m5-producer-push-read-chain-20261203/provider-order.json. Continue HeaderReady/SubResources and SubAllocated/SubReadSite before the formal16 full dependency scan and PublicQueries-final-source2.lean.

Start from this receipt's run.py, setup-overlay.py, compile.sh, source.patch, InspectCommands.lean, PublicQueries.lean, logs/X86ProducerPushMetadataClear-next-boundary.log and /var/tmp/kprog-tmp/formal65/lean. Prepend the next overlay ahead of formal65 and change setup-overlay.py's old path to formal65; unlink only each rebuilt module's individual output symlink.

No external blocker. This session ends after the three-provider metadata selection/source/address step.
'''
(d/'README.md').write_text(report)
Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal65/result.md').write_text(report)
print(json.dumps({'proof_commit':after,'proof_delta':[added,removed],'compiled_modules':len(labels),'public_query_pairs':len(queries),'counts':counts,'attempts':len(attempts)}))
