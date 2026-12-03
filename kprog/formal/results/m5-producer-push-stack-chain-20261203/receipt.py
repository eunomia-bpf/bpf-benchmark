from pathlib import Path
import hashlib,json,re,subprocess
root=Path('/workspaces/repository');d=Path(__file__).resolve().parent
before=(d/'baseline-head.txt').read_text().strip();after=(d/'proof-commit.txt').read_text().strip()
def git(*args):return subprocess.check_output(['git',*args],cwd=root,text=True).strip()
labels={'X86ProducerPushStackSource':'migrated','X86ProducerPushStorageSource':'identifiers','X86ProducerPushMetadataSource':'stack-current','X86ProducerPushPointerRead':'pointer-original','X86ProducerPushStackSetup':'stack-current','X86ProducerPushStackWidth':'stack-current'}
paths=['kprog/formal/KProgFormal/ClightRefinement/'+m+'.lean' for m in labels]
changed=[p for p in paths if 'PushPointerRead' not in p]
assert set(git('diff','--name-only',after+'^',after).splitlines())==set(changed)
prior=json.loads((root/'kprog/formal/results/m5-producer-push-providers-20261203/counts.json').read_text())
def tree(c):return {p:h for h,p in [row.split(' ',1) for row in git('ls-tree','-r','--format=%(objectname) %(path)',c,'--','kprog/formal/KProgFormal/ClightRefinement').splitlines()]}
trees={c:tree(c) for c in [before,after]};counts={};manifests={}
for app,entries in prior['source_manifest'].items():
 selected={c:{p:h for p,h in t.items() if app.lower() in Path(p).stem.lower() and p.endswith('.lean')} for c,t in trees.items()}
 assert selected[before]==selected[after]=={p:h for h,p in entries}
 count=sum(len(re.findall(r'^(?:(?:private|protected) )?(?:theorem|lemma)\s+',git('show',after+':'+p),re.M)) for p in selected[after])
 counts[app]={'modules':len(selected[after]),'declarations':count};assert counts[app]==prior['after'][app]
 manifests[app]={'source_blob_count':len(selected[after]),'manifest_sha256':hashlib.sha256(json.dumps(sorted(selected[after].items())).encode()).hexdigest()}
(d/'counts.json').write_text(json.dumps({'before_commit':before,'after_commit':after,'scope':prior['scope'],'before':counts,'after':counts,'identical_application_blobs':True,'source_manifest_reference':'kprog/formal/results/m5-producer-push-providers-20261203/counts.json','verified_manifests':manifests},indent=2)+'\n')
attempts=[{'label':p.stem,**json.loads(p.read_text())} for p in sorted((d/'logs').glob('*.json'))]
for m,label in labels.items():
 p='kprog/formal/KProgFormal/ClightRefinement/'+m+'.lean';r=next(x for x in attempts if x['label']==m+'-'+label)
 assert r['exit']==0 and not r['memory_cutoff']
 assert r['source_hashes'][p.removeprefix('kprog/formal/')]==hashlib.sha256((root/p).read_bytes()).hexdigest()
 assert git('show',after+':'+p)==(root/p).read_text().strip()
qs=json.loads((d/'query-names.json').read_text());closure=next(x for x in attempts if x['label']=='public-closure')
assert closure['exit']==0 and not closure['memory_cutoff']
log=(d/'logs/public-closure.log').read_text();assert not any(s in log for s in ['sorryAx','Lean.ofReduceBool','error:'])
for n in qs:assert "'"+n+"' depends on axioms:" in log or "'"+n+"' does not depend on any axioms" in log
assert not any(x['memory_cutoff'] for x in attempts)
verify=git('rev-parse',after+':kprog/verify');assert verify==git('rev-parse',before+':kprog/verify')
patch=subprocess.check_output(['git','diff',after+'^',after,'--',*changed],cwd=root);(d/'source.patch').write_bytes(patch)
stat=[row.split('\t') for row in git('diff','--numstat',after+'^',after,'--',*changed).splitlines()];added=sum(int(a) for a,b,p in stat);removed=sum(int(b) for a,b,p in stat)
summary={'baseline':before,'proof_commit':after,'proof_lines_added':added,'proof_lines_removed':removed,'runtime_production_lines_changed':0,'current_source_compiled_modules':list(labels),'public_theorem_query_pairs':len(qs),'forbidden_closure_axioms':[],'full_scan_run':False,'previous_full_scan_blocked_modules':353,'full_1317_query_suite_run':False,'next_module':'X86ProducerPushMetadataSelect','verify_tree':verify,'verifier_loads':0,'timing_runs':0,'attempts':attempts}
(d/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
table='\n'.join('| '+a+' | '+str(v['modules'])+'/'+str(v['declarations'])+' | '+str(v['modules'])+'/'+str(v['declarations'])+' |' for a,v in counts.items())
invocations='\n'.join('| '+x['label']+' | '+str(x['exit'])+' | '+format(x['seconds'],'.2f')+' | '+str(x['peak_pss_kib'])+' |' for x in attempts)
report=f'''# PUSH stack and metadata source proof migration

Proof commit: {after}. Baseline: {before}.

Six providers compile from current source: {', '.join(labels)}. Five proof files changed (+{added}/-{removed}); zero runtime production lines changed. The pointer-read provider compiles unchanged. The source-dependent definitions are noncomputable. Stack temporary identifiers follow current exported source 252/253; storage identifiers follow 232/233 and width returns 25/39. The stack-index expression preserves the exported outer cast to signed long, still evaluating to 40. The 14-step stack setup and 25-step setup/width execution theorems compile with their existing contracts.

Metadata extraction preserves the two actual preparation statements (first slot and end offset) before the six original clearing stages. The stage guards use current source flag identifiers 14/16/18/20/22/24. The source theorem includes both preparation statements; all six stage equations and flag-name equations are kernel checked. Diagnostic source-shape commands and their logs are retained.

All {len(qs)} public theorem type/axiom query pairs pass. Their closures contain neither sorryAx nor Lean.ofReduceBool. Existing imported semantic boundaries, including pointer-valued unsigned-long ADD, remain at their imported boundary.

Every invocation uses CPUs 16-19 and -j2 with the inherited 8 GiB summed-PSS guard. No memory cutoff occurred. Logs retain every attempt, command, source hash and starting patch. Retained dependency artifacts supply imports and do not establish current-source compilation of those dependency modules.

| Invocation | Exit | Seconds | Peak PSS KiB |
| --- | ---: | ---: | ---: |
{invocations}

| Application | Before modules/declarations | After modules/declarations |
| --- | ---: | ---: |
{table}

Counts inventory application-named ClightRefinement source modules and theorem/lemma declarations, including private/protected declarations. counts.json compares committed source blobs and recomputes declarations. These counts are independent of dependency-build coverage. The full dependency scan and 1,317-query suite remain pending; 353 blocked modules is the previous full-scan observation. Zero verifier loads and zero timing runs were performed. kprog/verify remains at tree {verify}.

## Exact next step

Compile and migrate kprog/formal/KProgFormal/ClightRefinement/X86ProducerPushMetadataSelect.lean against the completed providers. Its certificate must execute both preserved metadata preparation statements before the six stages. Continue through X86ProducerPushMetadataClearSource, ClearAddress, Clear, Current, Execute, Prefix, StorageSetup and the rest of the PUSH chain. The selected clearing source still expects the old byte-tag read/store and needs the current shared-tagword contract. Provider order: kprog/formal/results/m5-producer-push-read-chain-20261203/provider-order.json. Then continue HeaderReady/SubResources and SubAllocated/SubReadSite before the formal16 full dependency scan and PublicQueries-final-source2.lean.

Start from this receipt's run.py, setup-overlay.py, compile.sh, source.patch, InspectStages.lean, InspectIndex.lean and /var/tmp/kprog-tmp/formal64/lean. For the next task prepend its overlay before formal64 in run.py and change setup-overlay.py's old path to formal64. Unlink only the individual output symlink of each rebuilt module.

No external blocker. Remaining work is downstream proof migration, full dependency compilation and the complete closure suite. This session ends after the six-provider stack/metadata-source step.
'''
(d/'README.md').write_text(report)
Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal64/result.md').write_text(report)
print(json.dumps({'proof_commit':after,'proof_delta':[added,removed],'compiled_modules':len(labels),'public_query_pairs':len(qs),'counts':counts,'attempts':len(attempts)}))
