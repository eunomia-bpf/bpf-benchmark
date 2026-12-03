from pathlib import Path
import hashlib,json,re,subprocess
root=Path('/workspaces/repository')
d=Path(__file__).resolve().parent
before=(d/'baseline-head.txt').read_text().strip()
after=(d/'proof-commit.txt').read_text().strip()
def git(*a): return subprocess.check_output(['git',*a],cwd=root,text=True).strip()
def tree(c):
 return dict((p,h) for h,p in (r.split(' ',1) for r in git('ls-tree','-r','--format=%(objectname) %(path)',c,'--','kprog/formal/KProgFormal/ClightRefinement').splitlines()))
trees={c:tree(c) for c in (before,after)}
prior=json.loads((root/'kprog/formal/results/m5-producer-push-providers-20261203/counts.json').read_text())
counts={}; manifests={}
for app,entries in prior['source_manifest'].items():
 selected={c:{p:h for p,h in t.items() if app.lower() in Path(p).stem.lower() and p.endswith('.lean')} for c,t in trees.items()}
 assert selected[before]==selected[after]=={p:h for h,p in entries}
 n=sum(len(re.findall(r'^(?:(?:private|protected) )?(?:theorem|lemma)\s+',git('show',after+':'+p),re.M)) for p in selected[after])
 counts[app]={'modules':len(selected[after]),'declarations':n}
 assert counts[app]==prior['after'][app]
 manifests[app]={'source_blob_count':len(selected[after]),'manifest_sha256':hashlib.sha256(json.dumps(sorted(selected[after].items())).encode()).hexdigest()}
(d/'counts.json').write_text(json.dumps({'before_commit':before,'after_commit':after,'scope':prior['scope'],'before':counts,'after':counts,'identical_application_blobs':True,'source_manifest_reference':'kprog/formal/results/m5-producer-push-providers-20261203/counts.json','verified_manifests':manifests},indent=2)+'\n')
attempts=[{'label':p.stem,**json.loads(p.read_text())} for p in sorted((d/'logs').glob('*.json'))]
checks={'X86ProducerPushPrefix':'X86ProducerPushPrefix-after-prefix','X86ProducerPushReadPrefix':'X86ProducerPushReadPrefix-after-prefix','X86ProducerPushRspAddress':'X86ProducerPushRspAddress-migrated'}
for m,label in checks.items():
 r=next(x for x in attempts if x['label']==label)
 assert r['exit']==0 and not r['memory_cutoff']
 p='kprog/formal/KProgFormal/ClightRefinement/'+m+'.lean'
 assert r['source_hashes'][p.removeprefix('kprog/formal/')]==hashlib.sha256((root/p).read_bytes()).hexdigest()
 assert git('show',after+':'+p)==(root/p).read_text().strip()
qs=json.loads((d/'query-names.json').read_text())
closure=next(x for x in attempts if x['label']=='public-closure')
assert closure['exit']==0 and not closure['memory_cutoff']
log=(d/'logs/public-closure.log').read_text()
assert not any(a in log for a in ['sorryAx','Lean.ofReduceBool'])
for n in qs: assert "'"+n+"' depends on axioms:" in log or "'"+n+"' does not depend on any axioms" in log
assert not any(x['memory_cutoff'] for x in attempts)
verify=git('rev-parse',after+':kprog/verify')
assert verify==git('rev-parse',before+':kprog/verify')
changed=git('diff','--name-only',before,after).splitlines()
assert set(changed)=={'kprog/formal/KProgFormal/ClightRefinement/X86ProducerPushPrefix.lean','kprog/formal/KProgFormal/ClightRefinement/X86ProducerPushRspAddress.lean'}
patch=subprocess.check_output(['git','diff',before,after,'--',*changed],cwd=root)
(d/'source.patch').write_bytes(patch)
summary={'baseline':before,'proof_commit':after,'proof_lines_added':12,'proof_lines_removed':12,'runtime_production_lines_changed':0,'current_source_compiled_modules':list(checks),'public_theorem_query_pairs':len(qs),'forbidden_closure_axioms':[],'full_scan_run':False,'previous_full_scan_blocked_modules':353,'full_1317_query_suite_run':False,'next_module':'X86ProducerPushRspRead','verify_tree':verify,'verifier_loads':0,'timing_runs':0,'attempts':attempts}
(d/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
table='\n'.join('| '+a+' | '+str(v['modules'])+'/'+str(v['declarations'])+' | '+str(v['modules'])+'/'+str(v['declarations'])+' |' for a,v in counts.items())
invocations='\n'.join('| '+x['label']+' | '+str(x['exit'])+' | '+format(x['seconds'],'.2f')+' | '+str(x['peak_pss_kib'])+' |' for x in attempts)
report=f'''# PUSH prefix and RSP address proof migration

Proof commit: {after}. Baseline: {before}.

All three modules named for this step compile from current source: X86ProducerPushPrefix, X86ProducerPushReadPrefix and X86ProducerPushRspAddress. Nine source-derived definitions receive noncomputable annotations. The address certificate and its read premise now use current source temporary 255; the target certificate uses temporary 254. The current exported expressions are retained in logs/inspect-address-qualified.log. The genuine GPR address remains byte 64.

The diff changes 12 proof lines in each direction across two files. Runtime production changes are zero lines. X86ProducerPushReadPrefix compiles unchanged. All eight public theorem type/axiom query pairs pass, with neither sorryAx nor Lean.ofReduceBool in their closures. Existing imported semantic boundaries, including pointer-valued unsigned-long ADD, are retained.

Each invocation uses CPUs 16-19 and -j2 under the inherited 8 GiB summed-PSS guard; no memory cutoff occurred. The address compilation completes in 18.49 seconds with observed peak PSS 2828988 KiB. Commands, source hashes, source patches and every attempt are retained. The initial inspection used unresolved short names; its corrected qualified-name inspection passes.

| Invocation | Exit | Seconds | Peak PSS KiB |
| --- | ---: | ---: | ---: |
{invocations}

| Application | Before modules/declarations | After modules/declarations |
| --- | ---: | ---: |
{table}

These counts inventory application-named ClightRefinement source modules and theorem/lemma declarations, including private/protected declarations. counts.json compares committed source blobs and recomputes declarations. They are independent of dependency-build coverage. This step compiles three providers. The full dependency scan and 1,317-query suite remain pending; 353 blocked modules is the previous full-scan observation. There were zero verifier loads and zero timing runs. kprog/verify remains at tree {verify}.

## Exact next step

Migrate kprog/formal/KProgFormal/ClightRefinement/X86ProducerPushRspRead.lean against X86ProducerPushRspSource.reads and X86ProducerPushRspAddress.current_value. Its firstTemps, secondTemps, temps and lastCell still name temporaries 228/229/230; the current exported source names 254/255/256. Mark its source-dependent temporary-environment definitions noncomputable as required, then compile it from current source. Continue in provider order through X86ProducerPushRspStore, X86ProducerPushRspValue and the remaining PUSH chain.

Start from this receipt's run.py, setup-overlay.py, source.patch and /var/tmp/kprog-tmp/formal62/lean. For a fresh task add the new overlay before formal62 in run.py and change setup-overlay.py's old path to formal62. Before rebuilding each provider, unlink only its individual output symlink. Existing dependency artifacts are retained imports, not evidence of current-source compilation.

Provider ordering: kprog/formal/results/m5-producer-push-read-chain-20261203/provider-order.json. Following the PUSH chain, continue through HeaderReady/SubResources, SubAllocated/SubReadSite, then the retained formal16 dependency scan and PublicQueries-final-source2.lean. This session ends at the three-provider step named in its prompt.

No external blocker. Remaining work is downstream proof migration, the full dependency scan and the full public closure suite.
'''
(d/'README.md').write_text(report)
(root.parent/'.agent-state/kprog-lanes/coordinator/cx/formal62/result.md').write_text(report)
print(json.dumps({'proof_commit':after,'counts':counts,'query_pairs':len(qs),'next_module':'X86ProducerPushRspRead'}))
