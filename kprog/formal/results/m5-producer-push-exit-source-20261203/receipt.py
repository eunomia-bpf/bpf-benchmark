from pathlib import Path
import hashlib,json,re,subprocess
root=Path('/workspaces/repository'); d=Path(__file__).resolve().parent
before=(d/'baseline-head.txt').read_text().strip();after=(d/'proof-commit.txt').read_text().strip()
def git(*args): return subprocess.check_output(['git',*args],cwd=root,text=True).strip()
def tree(commit):
 rows=git('ls-tree','-r','--format=%(objectname) %(path)',commit,'--','kprog/formal/KProgFormal/ClightRefinement')
 return dict((p,h) for h,p in (row.split(' ',1) for row in rows.splitlines()))
trees={c:tree(c) for c in (before,after)}
prior=json.loads((root/'kprog/formal/results/m5-producer-push-providers-20261203/counts.json').read_text())
counts={}; manifests={}
for app,entries in prior['source_manifest'].items():
 selected={c:{p:h for p,h in t.items() if app.lower() in Path(p).stem.lower() and p.endswith('.lean')} for c,t in trees.items()}
 assert selected[before]==selected[after]=={p:h for h,p in entries}
 declarations=sum(len(re.findall(r'^(?:(?:private|protected) )?(?:theorem|lemma)\s+', (root/p).read_text(),re.M)) for p in selected[after])
 counts[app]={'modules':len(selected[after]),'declarations':declarations}
 assert counts[app]==prior['after'][app]
 manifests[app]={'source_blob_count':len(selected[after]),'manifest_sha256':hashlib.sha256(json.dumps(sorted(selected[after].items())).encode()).hexdigest()}
(d/'counts.json').write_text(json.dumps({'before_commit':before,'after_commit':after,'scope':prior['scope'],'before':counts,'after':counts,'identical_application_blobs':True,'source_manifest_reference':'kprog/formal/results/m5-producer-push-providers-20261203/counts.json','verified_manifests':manifests},indent=2)+'\n')
attempts=[{'label':p.stem,**json.loads(p.read_text())} for p in sorted((d/'logs').glob('*.json'))]
compiled=next(x for x in attempts if x['label']=='X86ProducerPushExitSource-migrated')
closure=next(x for x in attempts if x['label']=='public-closure')
assert compiled['exit']==closure['exit']==0 and not any(x['memory_cutoff'] for x in attempts)
source='KProgFormal/ClightRefinement/X86ProducerPushExitSource.lean'
assert compiled['source_hashes'][source]==hashlib.sha256((root/'kprog/formal'/source).read_bytes()).hexdigest()
assert git('show',after+':kprog/formal/'+source)==(root/'kprog/formal'/source).read_text().strip()
queries=json.loads((d/'query-names.json').read_text()); log=(d/'logs/public-closure.log').read_text()
for n in queries: assert "'"+n+"' depends on axioms:" in log or "'"+n+"' does not depend on any axioms" in log
assert 'sorryAx' not in log and 'Lean.ofReduceBool' not in log
assert git('rev-parse',before+':kprog/verify')==git('rev-parse',after+':kprog/verify')
patch=subprocess.check_output(['git','diff',before,after,'--','kprog/formal/KProgFormal/ClightRefinement/X86ProducerPushExitSource.lean'],cwd=root)
(d/'source.patch').write_bytes(patch)
summary={'baseline':before,'proof_commit':after,'proof_lines_added':1,'proof_lines_removed':1,'runtime_production_lines_changed':0,'current_source_compiled_modules':['X86ProducerPushExitSource'],'public_theorem_query_pairs':len(queries),'forbidden_closure_axioms':[],'full_scan_run':False,'previous_full_scan_blocked_modules':353,'next_module':'X86ProducerPushPrefix','verify_tree':git('rev-parse',after+':kprog/verify'),'attempts':attempts}
(d/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
table='\n'.join('| '+a+' | '+str(v['modules'])+'/'+str(v['declarations'])+' | '+str(v['modules'])+'/'+str(v['declarations'])+' |' for a,v in counts.items())
invocations='\n'.join('| '+x['label']+' | '+str(x['exit'])+' | '+format(x['seconds'],'.2f')+' | '+str(x['peak_pss_kib'])+' |' for x in attempts)
report=f'''# PUSH exit frame source certificate migration

Proof commit: {after}. Baseline: {before}.

X86ProducerPushExitSource marks its source-derived bodies definition noncomputable because the current export's identifiers are noncomputable. Its source equality, two-transition loop completion, and composed loop completion proofs compile unchanged. The proof diff is +1/-1 line; runtime production changes are zero lines.

All three public theorem type/axiom query pairs pass with neither sorryAx nor Lean.ofReduceBool in their closures. The source theorem uses propext, Classical.choice and Quot.sound. The execution theorems also expose CC.externalFunctionsSem and CC.inlineAssemblySem as imported boundaries. Pointer-valued unsigned-long ADD remains at its imported boundary.

The original compilation refused the computable definition. The migrated current-source compilation completes in {compiled['seconds']:.2f} seconds with observed peak PSS {compiled['peak_pss_kib']} KiB. Closure queries complete in {closure['seconds']:.2f} seconds. Each invocation uses CPUs 16-19 and -j2 under the inherited 8 GiB summed-PSS guard; no cutoff occurred. Commands, source hashes, patches and all attempts are retained.

| Invocation | Exit | Seconds | Peak PSS KiB |
| --- | ---: | ---: | ---: |
{invocations}

| Application | Before modules/declarations | After modules/declarations |
| --- | ---: | ---: |
{table}

Counts are application-named ClightRefinement source modules and theorem/lemma declarations including private/protected declarations. They are source inventories, independent of dependency-build coverage. counts.json compares committed source blobs and recomputes the declarations. This step builds one provider. The full scan and 1,317-query suite remain pending; 353 blocked modules is the previous full-scan observation. There were zero verifier loads and zero timing runs; kprog/verify is unchanged.

## Exact next step

Compile kprog/formal/KProgFormal/ClightRefinement/X86ProducerPushPrefix.lean from current source, then X86ProducerPushReadPrefix.lean, then X86ProducerPushRspAddress.lean, following kprog/formal/results/m5-producer-push-read-chain-20261203/provider-order.json. Start with this receipt's run.py, setup-overlay.py and the fresh /var/tmp/kprog-tmp/formal61/lean output overlay. For a fresh task replace formal61 in run.py with the new overlay and update setup-overlay.py to take formal61 as its old path. Before building each module remove only its individual output symlink. Existing dependency links are retained artifacts, not evidence of current-source compilation.

X86ProducerPushRspAddress still names currentRead temporary 229 and target temporary 228, while the current RSP source uses 254/255/256; inspect the current exported expressions before migrating that provider. Continue through HeaderReady/SubResources (19-entry header and shared tag word), SubAllocated/SubReadSite, then formal16 topo-guarded.py and PublicQueries-final-source2.lean. End this session at the completed source-certificate migration as instructed.

No external blocker. The remaining work is provider migration, the full dependency scan and the full public closure suite.
'''
(d/'README.md').write_text(report)
(root.parent/'.agent-state/kprog-lanes/coordinator/cx/formal61/result.md').write_text(report)
print(json.dumps({'proof_commit':after,'counts':counts,'query_pairs':len(queries),'next_module':'X86ProducerPushPrefix'}))
