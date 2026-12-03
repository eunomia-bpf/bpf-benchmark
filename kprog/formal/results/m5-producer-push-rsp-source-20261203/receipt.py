from pathlib import Path
import hashlib,json,re,subprocess
root=Path('/workspaces/repository');d=Path(__file__).parent
before=(d/'baseline-head.txt').read_text().strip();after=(d/'proof-commit.txt').read_text().strip()
prior=json.loads((root/'kprog/formal/results/m5-producer-push-providers-20261203/counts.json').read_text())
def tree(commit):
    rows=subprocess.check_output(['git','ls-tree','-r','--format=%(objectname) %(path)',commit,'--','kprog/formal/KProgFormal/ClightRefinement'],text=True,cwd=root)
    return {p:h for h,p in (row.split(' ',1) for row in rows.splitlines())}
trees={commit:tree(commit) for commit in [before,after]};counts={};manifests={}
for app,entries in prior['source_manifest'].items():
    baseline={p:h for p,h in trees[before].items() if app.lower() in Path(p).stem.lower() and p.endswith('.lean')}
    current={p:h for p,h in trees[after].items() if app.lower() in Path(p).stem.lower() and p.endswith('.lean')}
    assert baseline==current=={p:h for h,p in entries},app
    declarations=sum(len(re.findall(r'^(?:(?:private|protected) )?(?:theorem|lemma)\s+', (root/p).read_text(),re.M)) for p in current)
    counts[app]={'modules':len(current),'declarations':declarations}
    assert counts[app]==prior['after'][app]
    manifests[app]={'source_blob_count':len(current),'manifest_sha256':hashlib.sha256(json.dumps(sorted(current.items())).encode()).hexdigest()}
(d/'counts.json').write_text(json.dumps({'before_commit':before,'after_commit':after,'scope':prior['scope'],'before':counts,'after':counts,'identical_application_blobs':True,'source_manifest_reference':'kprog/formal/results/m5-producer-push-providers-20261203/counts.json','verified_manifests':manifests},indent=2)+'\n')
attempts=[{'label':p.stem,**json.loads(p.read_text())} for p in sorted((d/'logs').glob('*.json'))]
compiled=next(x for x in attempts if x['label']=='X86ProducerPushRspSource-migrated3');closure=next(x for x in attempts if x['label']=='public-closure-final')
assert compiled['exit']==closure['exit']==0
source='KProgFormal/ClightRefinement/X86ProducerPushRspSource.lean'
assert compiled['source_hashes'][source]==hashlib.sha256((root/'kprog/formal'/source).read_bytes()).hexdigest()
query_log=(d/'logs/public-closure-final.log').read_text();names=json.loads((d/'query-names.json').read_text())
for name in names:
    assert "'"+name+"' depends on axioms:" in query_log or "'"+name+"' does not depend on any axioms" in query_log
assert 'sorryAx' not in query_log and 'Lean.ofReduceBool' not in query_log
assert all(not x['memory_cutoff'] for x in attempts)
summary={'baseline':before,'proof_commit':after,'proof_lines_added':16,'proof_lines_removed':16,'runtime_production_lines_changed':0,'current_source_compiled_modules':['X86ProducerPushRspSource'],'public_theorem_query_pairs':len(names),'forbidden_closure_axioms':[],'full_scan_run':False,'previous_full_scan_blocked_modules':353,'next_module':'X86ProducerPushExitSource','attempts':attempts}
(d/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
table='\n'.join('| '+app+' | '+str(x['modules'])+'/'+str(x['declarations'])+' | '+str(x['modules'])+'/'+str(x['declarations'])+' |' for app,x in counts.items())
invocations='\n'.join('| '+x['label']+' | '+str(x['exit'])+' | '+format(x['seconds'],'.2f')+' | '+str(x['peak_pss_kib'])+' |' for x in attempts)
report=f'''# PUSH RSP source certificate migration

Proof commit: {after}. Baseline: {before}.

X86ProducerPushRspSource now names the actual exported RSP input temporaries 254/255/256 and stack loop fragments 47/48. Source-derived definitions are noncomputable. The proof-source diff is +16/-16 lines in one module; runtime production code has zero changed lines. The actual first, second and third assignments and following loop are printed by InspectRsp.lean in logs/inspect-rsp.log.

The migrated module compiles from current source, with the successful source hash matching the committed source. All five public theorem type/axiom query pairs pass, with neither sorryAx nor Lean.ofReduceBool in their closures. CC.externalFunctionsSem and CC.inlineAssemblySem remain visible imported boundaries. This step completes one source-certificate migration.

The first attempt found a missing dependency link in the new output overlay. The second attempt exposed the remaining stale second temporary. The retained public-closure attempt before a successful module build also reported its missing output. All attempts, patches, commands and receipts remain recorded. The final compile completes in {compiled['seconds']:.2f} seconds with {compiled['peak_pss_kib']} KiB observed peak PSS; the closure query completes in {closure['seconds']:.2f} seconds. Each invocation uses CPUs 16-19 and -j2 under the inherited 8 GiB summed-PSS guard; no cutoff occurred.

| Invocation | Exit | Seconds | Peak PSS KiB |
| --- | ---: | ---: | ---: |
{invocations}

| Application | Before modules/declarations | After modules/declarations |
| --- | ---: | ---: |
{table}

Application counts are application-named ClightRefinement source modules and theorem/lemma declarations, including private/protected declarations. They are source inventories, independent of dependency-build coverage. counts.json verifies identical application source blobs at both commits and recomputes declaration counts. The full dependency scan and 1,317-query suite were not run in this step; the earlier 353 blocked modules remain the last full-scan observation. No verifier load or timing run occurred; kprog/verify is unchanged.

## Exact next step

Compile kprog/formal/KProgFormal/ClightRefinement/X86ProducerPushExitSource.lean from current source into the next task overlay, then follow kprog/formal/results/m5-producer-push-read-chain-20261203/provider-order.json. Start from this directory's run.py and the fresh /var/tmp/kprog-tmp/formal60/lean overlay. It contains the new RSP source artifact and per-file links to formal59 dependencies. Before compiling a module remove its individual output symlink; artifact presence alone establishes no current-source build result. setup-overlay.py records overlay construction for a fresh target path.

The later X86ProducerPushRspAddress.lean still names temporary 229 for currentRead and 228 for target; inspect the current expressions when migrating that provider. The new source reads certificate uses 254/255/256. Continue through the provider chain, then HeaderReady/SubResources (19-entry header and shared tag word), SubAllocated/SubReadSite, formal16 topo-guarded.py full dependency scan and PublicQueries-final-source2.lean 1,317-query suite. Pointer-valued unsigned-long ADD remains at its imported boundary.

No external blocker. Remaining work is the provider chain and downstream contracts, followed by the complete dependency and closure scans.
'''
(d/'README.md').write_text(report)
(Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal60')/'result.md').write_text(report)
print(json.dumps({'counts':counts,'query_pairs':len(names),'proof_commit':after}))
