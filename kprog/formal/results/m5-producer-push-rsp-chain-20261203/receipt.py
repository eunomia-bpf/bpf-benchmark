from pathlib import Path
import hashlib,json,re,subprocess
root=Path('/workspaces/repository');d=Path(__file__).resolve().parent
before=(d/'baseline-head.txt').read_text().strip();after=(d/'proof-commit.txt').read_text().strip()
def git(*args):return subprocess.check_output(['git',*args],cwd=root,text=True).strip()
mods=['X86ProducerPushRspRead','X86ProducerPushRspStore','X86ProducerPushRspValue','X86ProducerPushRspExecute','X86ProducerPushRspResources','X86ProducerPushRspPrefix']
paths=['kprog/formal/KProgFormal/ClightRefinement/'+m+'.lean' for m in mods]
assert set(git('diff','--name-only',after+'^',after).splitlines())==set(paths)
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
labels=['migrated','updated','updated','updated','current','current']
for m,label,p in zip(mods,labels,paths):
 r=next(x for x in attempts if x['label']==m+'-'+label)
 assert r['exit']==0 and not r['memory_cutoff']
 assert r['source_hashes'][p.removeprefix('kprog/formal/')]==hashlib.sha256((root/p).read_bytes()).hexdigest()
 assert git('show',after+':'+p)==(root/p).read_text().strip()
qs=json.loads((d/'query-names.json').read_text());closure=next(x for x in attempts if x['label']=='public-closure-current')
assert closure['exit']==0 and not closure['memory_cutoff']
log=(d/'logs/public-closure-current.log').read_text()
assert not any(s in log for s in ['sorryAx','Lean.ofReduceBool','error:'])
for n in qs:assert "'"+n+"' depends on axioms:" in log or "'"+n+"' does not depend on any axioms" in log
assert not any(x['memory_cutoff'] for x in attempts)
verify=git('rev-parse',after+':kprog/verify');assert verify==git('rev-parse',before+':kprog/verify')
(d/'source.patch').write_bytes(subprocess.check_output(['git','diff',before,after,'--',*paths],cwd=root))
summary={'baseline':before,'proof_commit':after,'proof_lines_added':25,'proof_lines_removed':17,'runtime_production_lines_changed':0,'current_source_compiled_modules':mods,'public_theorem_query_pairs':len(qs),'forbidden_closure_axioms':[],'full_scan_run':False,'previous_full_scan_blocked_modules':353,'full_1317_query_suite_run':False,'next_module':'X86ProducerPushStackSource','verify_tree':verify,'verifier_loads':0,'timing_runs':0,'attempts':attempts}
(d/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
table='\n'.join('| '+a+' | '+str(v['modules'])+'/'+str(v['declarations'])+' | '+str(v['modules'])+'/'+str(v['declarations'])+' |' for a,v in counts.items())
invocations='\n'.join('| '+x['label']+' | '+str(x['exit'])+' | '+format(x['seconds'],'.2f')+' | '+str(x['peak_pss_kib'])+' |' for x in attempts)
report=f'''# PUSH RSP proof-chain migration

Proof commit: {after}. Baseline: {before}.

Six providers compile from current source: {', '.join(mods)}. RSP temporary identifiers follow current exported source 254/255/256. Seven source-dependent definitions are noncomputable. Store permissions use the current 19 source locals. The post-store ghost View now preserves its shared numeric tag-word read using the actual separation of source local 8 and GPR local 0. Existing byte 64 RSP and byte 72 scalar-tag observations remain proved. The diff is +25/-17 proof lines across six files, with zero runtime production lines changed.

All ten public theorem type/axiom query pairs pass. Their closures contain neither sorryAx nor Lean.ofReduceBool. Existing imported semantic boundaries, including pointer-valued unsigned-long ADD, remain at their imported boundary.

Every invocation uses CPUs 16-19 and -j2 with the inherited 8 GiB summed-PSS guard. No memory cutoff occurred. All attempts, commands, source hashes and start patches are retained. The first closure attempt records the missing resource artifact while that provider was still being migrated; public-closure-current checks all six completed artifacts.

| Invocation | Exit | Seconds | Peak PSS KiB |
| --- | ---: | ---: | ---: |
{invocations}

| Application | Before modules/declarations | After modules/declarations |
| --- | ---: | ---: |
{table}

Counts inventory application-named ClightRefinement source modules and theorem/lemma declarations, including private/protected declarations. counts.json compares committed source blobs and recomputes declarations. These counts are independent of dependency-build coverage. Six current-source provider compilations completed this step. The full dependency scan and 1,317-query suite remain pending; 353 blocked modules is the previous full-scan observation. Zero verifier loads and zero timing runs were performed. kprog/verify remains at tree {verify}.

## Exact next step

Compile and migrate kprog/formal/KProgFormal/ClightRefinement/X86ProducerPushStackSource.lean against the completed RSP prefix, then continue provider order through PushStorageSource, PushMetadataSource, PushPointerRead, PushStackSetup and the rest of the PUSH chain. Provider ordering is retained at kprog/formal/results/m5-producer-push-read-chain-20261203/provider-order.json. Then continue HeaderReady/SubResources and SubAllocated/SubReadSite before the formal16 dependency scan and PublicQueries-final-source2.lean.

Start from this receipt's run.py, setup-overlay.py, compile.sh, source.patch and /var/tmp/kprog-tmp/formal63/lean. For a new task prepend its new overlay before formal63 in run.py and change setup-overlay.py's old path to formal63. Unlink only each module's individual output symlink before compiling it. Retained dependency artifacts supply imports; they do not establish current-source compilation of their modules.

No external blocker. Remaining work is downstream proof migration, full dependency compilation and the complete public closure suite. This session ends after the six-provider RSP step.
'''
(d/'README.md').write_text(report)
Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal63/result.md').write_text(report)
print(json.dumps({'proof_commit':after,'compiled_modules':len(mods),'public_query_pairs':len(qs),'counts':counts,'attempts':len(attempts)}))
