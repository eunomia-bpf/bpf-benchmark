from pathlib import Path
import subprocess,json,hashlib,shutil,re
repo=Path('/workspaces/repository');d=Path(__file__).parent
out=repo/'kprog/formal/results/m5-producer-header-migration-boundary-20261203'
out.mkdir(parents=True,exist_ok=True)
def git(*args):return subprocess.check_output(['git',*args],cwd=repo,text=True).strip()
initial=(d/'start-head.txt').read_text().strip();current=git('rev-parse','HEAD')
def counts_at(rev):
 prefix='kprog/formal/KProgFormal/ClightRefinement'
 paths=git('ls-tree','-r','--name-only',rev,'--',prefix).splitlines()
 declarations=git('grep','-n','-E',r'^(private |protected |noncomputable )*(theorem|lemma)[[:space:]]',rev,'--',prefix).splitlines()
 result={}
 for app in ['Cilium','BCC','Katran','OTel','Tetragon','Tracee']:
  ps={p for p in paths if app in Path(p).name and p.endswith('.lean')}
  result[app]={'modules':len(ps),'declarations':sum(line.split(':',3)[1] in ps for line in declarations)}
 return result
before=counts_at(initial);after=counts_at(current)
modules=['X86CallFrameClearWord','X86CallFrameClear','X86CallFrameComplete','X86ProducerHeaderSource','X86ProducerCacheAllocation']
records={m:json.loads((d/'logs'/(m+'-initial.json')).read_text()) for m in modules}
for m,r in records.items():
 assert not r['memory_cutoff']
 source='kprog/formal/KProgFormal/ClightRefinement/'+m+'.lean'
 assert hashlib.sha256(subprocess.check_output(['git','show',initial+':'+source],cwd=repo)).hexdigest()==r['source_hashes'][source.removeprefix('kprog/formal/')]
 assert (r['exit']==0)==(m in modules[:3])
query=json.loads((d/'logs/closure-initial.json').read_text());qlog=(d/'logs/closure-initial.log').read_text()
assert query['exit']==0 and qlog.count('depends on axioms:')==26
assert not any(t in qlog for t in ['sorryAx','Lean.ofReduceBool','error:'])
errors={m:re.findall(r'^.*?:\d+:\d+: error[^\n]*',(d/'logs'/(m+'-initial.log')).read_text(),re.M) for m in modules[3:]}
next_step=('Start with X86ProducerCacheAllocation.lean: use the actual single ___x86_stack_value_tagw array of one volatile unsigned long for every tag place, and the six actual volatile pointer locals for pointer places. Then migrate X86ProducerHeaderSource.lean against Clight/X86ProgramProfileParts/Part031.lean: relocate the actual header cut, enumerate actual assignments and types, and derive actual field offsets. The current _30 suffix begins at binding._tagw, so it cannot locate the earlier _cells assignment. Propagate the new source interface through HeaderLocals/Target/Rhs/Store/Initialize before constructing HeaderViews and HeaderComplete; derive initialized numeric tag-word reads from the real preceding store rather than rights alone. Then propagate Nonvolatile and tag/cache separation through remaining release callers, apply applicable formal16 drafts, run the full dependency scan and retained 1,317-query suite. Pointer-valued unsigned-long ADD remains at its imported boundary.')
summary=('The producer migration starts before the two View constructors: current-source compilation rejects both allocation and header-source modules. Both reference six removed ___x86_stack_value_tag_N identifiers. The actual producer declares one ___x86_stack_value_tagw array of one volatile unsigned long and six volatile pointer locals. The imported _30 source suffix begins with binding._tagw initialization; its old forward search for _cells therefore fails. Noncomputable annotations and original source/header identities also require migration. No proof interface or production source was changed in this diagnosis step.')
receipt={'before_head':initial,'after_head':current,'production_commit':None,'proof_commit':None,'production_lines':{'added':0,'removed':0},'proof_lines':{'added':0,'removed':0},'before_counts':before,'after_counts':after,'count_kind':'application-specific source modules/theorem declarations; full dependency scan pending','compiled_modules':modules[:3],'failed_modules':modules[3:],'compiler_receipts':records,'failure_heads':errors,'queries':query,'closure_query_count':26,'sorryAx':False,'Lean_ofReduceBool':False,'imported_semantic_axioms':['CC.externalFunctionsSem','CC.inlineAssemblySem'],'stock_verifier_loads':0,'verification_tool_commit_used':None,'timing_runs':0,'full_scan_rerun':False,'retained_1317_query_suite_rerun':False,'complete_task':False,'completed_step':'located and retained producer migration prerequisite failures','diagnosis':summary,'next':next_step,'blockers':['Producer allocation and source interfaces require shared tag-word migration before HeaderViews/HeaderComplete can compile'],'external_blockers':[],'task_worktree_removed':True}
(out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
rows=['# Producer header migration boundary','',summary,'',f'Source commit: {initial}. Production +0/-0; library proof +0/-0.','',
'Three clearing modules compile from current source; two producer prerequisites fail with retained diagnostics. Twenty-six closure queries pass without sorryAx or Lean.ofReduceBool. Existing CC.externalFunctionsSem and CC.inlineAssemblySem remain explicit. CPUs 16-19, one compiler, 8 GiB guard; no memory cutoff.','',
'| Module | Result | Seconds | Peak PSS KiB |','| --- | --- | ---: | ---: |']
for m,r in records.items():rows.append(f'| {m} | {"pass" if r["exit"]==0 else "fail"} | {r["seconds"]:.2f} | {r["peak_pss_kib"]:,} |')
rows+=['','| Application | Before modules/declarations | After modules/declarations |','| --- | ---: | ---: |']
for app,v in before.items():rows.append(f'| {app} | {v["modules"]}/{v["declarations"]} | {after[app]["modules"]}/{after[app]["declarations"]} |')
rows+=['','Counts are source inventory at the named commits, not compiled closure coverage. Full dependency compilation and the retained 1,317-query suite remain pending. Zero stock-verifier loads and timing runs.','',
'An artifact overlay supplied prerequisite objects, with the five target objects removed before each current-source compilation. The unchanged task worktree was dropped after completion; no task-owned compiler remains active. Source hashes, empty source patches, all diagnostics, closure output and actual imported producer excerpts are retained.','',next_step,'',
'Files to start from: kprog/formal/KProgFormal/ClightRefinement/X86ProducerCacheAllocation.lean, X86ProducerHeaderSource.lean, and kprog/formal/KProgFormal/Clight/X86ProgramProfileParts/Part031.lean. Related retained migration drafts and full-scan drivers remain under coordinator/cx/formal16/.','',
'No external blocker. The producer prerequisite migrations remain the next proof step.','']
(out/'README.md').write_text('\n'.join(rows));(d/'result.md').write_text('\n'.join(rows)+f'\nReceipt: {out.relative_to(repo)}/\n')
for name in ['run.py','overlay.py','PublicQueries.lean','compile-source.sh','compile-allocation.sh','check-closure.sh','imported-producer-cut.txt','receipt.py']:shutil.copyfile(d/name,out/name)
shutil.copytree(d/'logs',out/'logs',dirs_exist_ok=True)
print(json.dumps({'source':initial,'before_counts':before,'after_counts':after,'closure_queries':26,'receipt':str(out)}))
