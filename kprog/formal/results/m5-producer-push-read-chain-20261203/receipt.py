from pathlib import Path
import hashlib,json,re,subprocess
root=Path('/workspaces/repository');d=Path(__file__).parent
before=(d/'baseline-head.txt').read_text().strip();after=(d/'proof-commit.txt').read_text().strip()
prior=json.loads((root/'kprog/formal/results/m5-producer-push-providers-20261203/counts.json').read_text())
def tree(commit):
    rows=subprocess.check_output(['git','ls-tree','-r','--format=%(objectname) %(path)',commit,'--','kprog/formal/KProgFormal/ClightRefinement'],text=True,cwd=root)
    return {p:h for h,p in (row.split(' ',1) for row in rows.splitlines())}
trees={commit:tree(commit) for commit in [before,after]}
counts={};manifests={}
for app,entries in prior['source_manifest'].items():
    baseline={p:h for p,h in trees[before].items() if app.lower() in Path(p).stem.lower() and p.endswith('.lean')}
    current={p:h for p,h in trees[after].items() if app.lower() in Path(p).stem.lower() and p.endswith('.lean')}
    retained={p:h for h,p in entries}
    assert baseline==current==retained,app
    declarations=sum(len(re.findall(r'^(?:(?:private|protected) )?(?:theorem|lemma)\s+', (root/p).read_text(),re.M)) for p in current)
    counts[app]={'modules':len(current),'declarations':declarations}
    assert counts[app]==prior['after'][app],(app,counts[app],prior['after'][app])
    manifests[app]={'source_blob_count':len(current),'manifest_sha256':hashlib.sha256(json.dumps(sorted(current.items())).encode()).hexdigest()}
(d/'counts.json').write_text(json.dumps({'before_commit':before,'after_commit':after,'scope':prior['scope'],'before':counts,'after':counts,'identical_application_blobs':True,'source_manifest_reference':'kprog/formal/results/m5-producer-push-providers-20261203/counts.json','verified_manifests':manifests},indent=2)+'\n')
attempts=[]
for path in sorted((d/'logs').glob('*.json')):
    row=json.loads(path.read_text())
    if 'command' in row:
        attempts.append({'label':path.stem,**row})
assert all(not row['memory_cutoff'] for row in attempts)
closure=next(row for row in attempts if row['label']=='public-closure')
diagnostic=next(row for row in attempts if row['label']=='inspect-rsp-narrow')
assert closure['exit']==diagnostic['exit']==0
summary={'baseline':before,'proof_commit':after,'proof_lines_added':4,'proof_lines_removed':4,'runtime_production_lines_changed':0,'current_source_compiled_modules':['X86ProducerPushReadValue','X86ProducerPushRead','X86ProducerPushReadReturn'],'public_theorem_query_pairs':9,'forbidden_closure_axioms':[],'remaining_first_module':'X86ProducerPushRspSource','attempts':attempts}
(d/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
table='\n'.join('| '+app+' | '+str(x['modules'])+'/'+str(x['declarations'])+' | '+str(x['modules'])+'/'+str(x['declarations'])+' |' for app,x in counts.items())
invocations='\n'.join('| '+x['label']+' | '+str(x['exit'])+' | '+format(x['seconds'],'.2f')+' | '+str(x['peak_pss_kib'])+' |' for x in attempts)
report=f'''# PUSH reader continuation migration and RSP source boundary

Proof commit: {after}. Baseline: {before}.

X86ProducerPushRead.continuation and X86ProducerPushReadReturn.save, following and temps now have noncomputable declarations for the current generated export. The proof-source diff is +4/-4 lines in two modules. Removing those four declaration modifiers reproduces the baseline source byte for byte. Theorem statements and proof bodies are identical. Runtime production code is unchanged.

X86ProducerPushReadValue compiles from current source. X86ProducerPushRead and X86ProducerPushReadReturn move from retained failed current-source attempts to successful current-source builds. Their successful command receipts match the committed source hashes. All nine public theorem type/axiom query pairs pass, with neither sorryAx nor Lean.ofReduceBool in their closures. CC.externalFunctionsSem and CC.inlineAssemblySem remain visible imported boundaries.

The batch reached X86ProducerPushRspSource. Its first compile reported noncomputable declarations. A retained draft adds those modifiers and exposes two remaining source mismatches: reads names _t'230 where the current third statement writes _t'256 and reads through _t'255; stackLoop names fragments 27/28 where the actual post-reader sequence contains loop fragments 47/48. InspectRspNarrow.lean checks and logs those actual expressions. The noncompiling RSP modifier draft is retained in rsp-source-draft.patch; the tracked RSP source equals the baseline. The original broad inspection attempt and its type error are retained separately.

CPU affinity is 16-19, each Lean invocation uses -j2, and the inherited summed-PSS guard records no memory cutoff. Peak observed PSS is {max(x['peak_pss_kib'] for x in attempts)} KiB.

| Invocation | Exit | Seconds | Peak PSS KiB |
| --- | ---: | ---: | ---: |
{invocations}

| Application | Before modules/declarations | After modules/declarations |
| --- | ---: | ---: |
{table}

The application counts are application-named ClightRefinement source modules and theorem/lemma declarations, including private/protected declarations. They are source inventories, independent of dependency-build coverage. counts.json verifies all retained application source blobs against both commits and recomputes the declaration counts. No full-scan or application verification-count change is established by this step. No verifier load or timing run was performed; kprog/verify is unchanged.

## Next step

Start with kprog/formal/KProgFormal/ClightRefinement/X86ProducerPushRspSource.lean and this directory's rsp-source-draft.patch, logs/X86ProducerPushRspSource-migrated1.log and logs/inspect-rsp-narrow.log. Migrate that source certificate to the actual third temporary and loop fragments. Compile it from current source into a new task overlay, then continue with X86ProducerPushExitSource and the subsequent entries of provider-order.json. The RSP address/read providers still mention the previous temporary identifiers and need to follow the actual source expression.

Use /var/tmp/kprog-tmp/formal59/lean for the three freshly compiled reader artifacts and its per-file links to earlier dependencies. Remove an individual output link before compiling a provider locally. Artifact presence establishes no current-source compatibility result. continue.py contains the retained compiler-driven modifier migration; its existing attempt labels and receipts are immutable, so use fresh labels for changed source.

After the provider chain compiles, migrate HeaderReady/SubResources to the current 19-entry header and shared tag-word contract, then SubAllocated/SubReadSite, the full dependency scan and the 1,317-query suite. The earlier 353 blocked modules remain open. Formal16 topo-guarded.py and PublicQueries-final-source2.lean remain the full-scan starting points. Pointer-valued unsigned-long ADD remains at its imported boundary.

This session completes the reader continuation migration and records the next RSP source diagnosis. No external blocker. The remaining internal boundary is the current-source RSP certificate migration, followed by the rest of the provider chain and header/resource contracts.
'''
(d/'README.md').write_text(report)
state=Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal59')
(state/'result.md').write_text(report)
print('Verified application counts:',json.dumps(counts))
print('Attempts:',len(attempts),'public theorem query pairs:',9)
