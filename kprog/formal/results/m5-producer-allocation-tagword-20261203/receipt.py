from pathlib import Path
import subprocess,json,hashlib,shutil,re
repo=Path('/workspaces/repository');d=Path(__file__).parent
out=repo/'kprog/formal/results/m5-producer-allocation-tagword-20261203'
out.mkdir(parents=True,exist_ok=True)
def git(*args):return subprocess.check_output(['git',*args],cwd=repo,text=True).strip()
initial=(d/'start-head.txt').read_text().strip()
proof=re.search(r'pushed ([0-9a-f]{40})',(d/'proof-commit.out').read_text()).group(1)
source='kprog/formal/KProgFormal/ClightRefinement/X86ProducerCacheAllocation.lean'
def counts_at(rev):
 prefix='kprog/formal/KProgFormal/ClightRefinement'
 paths=git('ls-tree','-r','--name-only',rev,'--',prefix).splitlines()
 declarations=git('grep','-n','-E',r'^(private |protected |noncomputable )*(theorem|lemma)[[:space:]]',rev,'--',prefix).splitlines()
 result={}
 for app in ['Cilium','BCC','Katran','OTel','Tetragon','Tracee']:
  ps={p for p in paths if app in Path(p).name and p.endswith('.lean')}
  result[app]={'modules':len(ps),'declarations':sum(line.split(':',3)[1] in ps for line in declarations)}
 return result
before=counts_at(initial);after=counts_at(proof)
modules=['X86CallFrameClearWord','X86CallFrameClear','X86CallFrameComplete','X86ProducerCacheAllocation']
records={m:json.loads((d/'logs'/(m+'-v2.json')).read_text()) for m in modules}
for m,r in records.items():
 assert r['exit']==0 and not r['memory_cutoff']
 src='kprog/formal/KProgFormal/ClightRefinement/'+m+'.lean'
 assert hashlib.sha256(subprocess.check_output(['git','show',proof+':'+src],cwd=repo)).hexdigest()==r['source_hashes'][src.removeprefix('kprog/formal/')]
query=json.loads((d/'logs/closure-final.json').read_text());qlog=(d/'logs/closure-final.log').read_text()
assert query['exit']==0 and qlog.count('depends on axioms:')==27
assert not any(t in qlog for t in ['sorryAx','Lean.ofReduceBool','error:'])
delta=git('show','--format=','--numstat',proof,'--',source).split()
next_step=('Migrate kprog/formal/KProgFormal/ClightRefinement/X86ProducerHeaderSource.lean against the actual producer in Clight/X86ProgramProfileParts/Part031.lean. Replace the six removed tag identifiers with the single ___x86_stack_value_tagw array of one volatile unsigned long and six volatile pointer locals. Relocate the header cut before _cells: the old _30 suffix starts at binding._tagw after _cells. Enumerate the actual header assignments, types and offsets, then propagate through HeaderLocals/Target/Rhs/Store/Initialize and HeaderViews/HeaderComplete. Derive the initialized numeric shared-word read from the preceding source store. Continue the retained formal16 drafts, full dependency scan and 1,317-query suite. Pointer-valued unsigned-long ADD stays at its imported boundary.')
summary=('X86ProducerCacheAllocation.owned now allocates the actual shared volatile tag-word array and six volatile pointer locals. All six tag places use one allocated block at offset zero. The proof retains original cache permissions, ownership, block separation and lifetime. Noncomputable definitions follow the imported producer declarations. Production source is unchanged.')
receipt={'before_head':initial,'proof_commit':proof,'production_commit':None,'production_lines':{'added':0,'removed':0},'proof_lines':{'added':int(delta[0]),'removed':int(delta[1])},'before_counts':before,'after_counts':after,'count_kind':'application-specific source modules/theorem declarations; full dependency scan pending','compiled_modules':modules,'compiler_receipts':records,'queries':query,'closure_query_count':27,'sorryAx':False,'Lean_ofReduceBool':False,'owned_axioms':['propext','Classical.choice','Quot.sound'],'stock_verifier_loads':0,'verification_tool_commit_used':None,'timing_runs':0,'full_scan_rerun':False,'retained_1317_query_suite_rerun':False,'complete_task':False,'completed_step':'shared-tagword producer allocation proof migration','next':next_step,'external_blockers':[],'remaining_proof_blockers':['Producer header source and downstream interfaces still need migration'],'work_mode':'shared formal tree, committed through the prescribed private-index helper','build_overlay':'/var/tmp/kprog-tmp/formal29/lean','baseline_receipt':'kprog/formal/results/m5-producer-header-migration-boundary-20261203/','initial_build_setup_error':'Lean package resolution required a complete artifact overlay; corrected before four successful current-source compiles'}
(out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
rows=['# Shared tag-word producer allocation proof','',summary,'',f'Proof commit: {proof}. Production +0/-0; library proof +{delta[0]}/-{delta[1]}.','',
'Four modules compile from current source, and 27 closure queries pass without sorryAx or Lean.ofReduceBool. The allocation theorem depends only on propext, Classical.choice and Quot.sound. Existing external-function and inline-assembly semantic axioms remain visible in clearing queries. One compiler, CPUs 16-19, 8 GiB PSS guard; no cutoff.','',
'| Module | Result | Seconds | Peak PSS KiB |','| --- | --- | ---: | ---: |']
for m,r in records.items():rows.append(f'| {m} | pass | {r["seconds"]:.2f} | {r["peak_pss_kib"]:,} |')
rows+=['','| Application | Before modules/declarations | After modules/declarations |','| --- | ---: | ---: |']
for app,v in before.items():rows.append(f'| {app} | {v["modules"]}/{v["declarations"]} | {after[app]["modules"]}/{after[app]["declarations"]} |')
rows+=['','Counts are source inventory at the named commits, not compiled closure coverage. The generic allocation module was already present in the inventory. Full dependency compilation and the retained 1,317-query suite remain pending. Zero stock-verifier loads and timing runs.','',
'Current-source compilation used a complete artifact overlay with all four target objects replaced by the newly compiled objects. Other prerequisite objects came from the shared build cache. The initial incomplete-overlay import error and its corrected run are retained. No task-owned compiler remains active. Source hashes and patches are retained with every command.','',
'Per the task prompt, this proof-only step was edited in the shared formal tree and committed with the private-index helper; no generator worktree or production change was needed.','',next_step,'','No external blocker. The remaining producer header and downstream migrations are proof work.','']
(out/'README.md').write_text('\n'.join(rows));(d/'result.md').write_text('\n'.join(rows)+f'\nReceipt: {out.relative_to(repo)}/\n')
for name in ['run.py','PublicQueries.lean','compile.sh','check-closure.sh','receipt.py','compile.out','compile-v2.out','check-closure.out','proof-commit.out']:shutil.copyfile(d/name,out/name)
shutil.copytree(d/'logs',out/'logs',dirs_exist_ok=True)
print(json.dumps({'proof_commit':proof,'before_counts':before,'after_counts':after,'closure_queries':27,'receipt':str(out)}))
