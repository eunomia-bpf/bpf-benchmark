from pathlib import Path
import subprocess,json,hashlib,shutil,re
repo=Path('/workspaces/repository');d=Path(__file__).parent
out=repo/'kprog/formal/results/m5-producer-header-rhs-tagword-20261203'
out.mkdir(parents=True,exist_ok=True)
def git(*args):return subprocess.check_output(['git',*args],cwd=repo,text=True).strip()
initial=(d/'start-head.txt').read_text().strip()
proof=re.search(r'pushed ([0-9a-f]{40})',(d/'proof-commit.out').read_text()).group(1)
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
record=json.loads((d/'logs/X86ProducerHeaderRhs-v1.json').read_text())
query=json.loads((d/'logs/closure.json').read_text())
assert all(r['exit']==0 and not r['memory_cutoff'] for r in [record,query])
q=(d/'logs/closure.log').read_text();assert q.count('depends on axioms')==5
assert 'sorryAx' not in q and 'Lean.ofReduceBool' not in q
for src,h in record['source_hashes'].items():assert hashlib.sha256((repo/'kprog/formal'/src).read_bytes()).hexdigest()==h
changes=git('show','--format=','--numstat',proof,'--','kprog/formal/KProgFormal/ClightRefinement').splitlines()
added=sum(int(x.split()[0]) for x in changes);removed=sum(int(x.split()[1]) for x in changes)
next_step=('Start with kprog/formal/KProgFormal/ClightRefinement/X86ProducerHeaderStore.lean: migrate Fin 24 to Fin 19, update the actual header-size certificate and pointer-type access cases, and compile its 19 source assignment transitions against the migrated RHS and target proofs. Then migrate X86ProducerHeaderInitialize.lean and the HeaderViews/HeaderComplete consumers; derive the initialized numeric shared-word read from the preceding volatile source store. Continue the retained formal16 downstream drafts, full dependency scan and 1,317-query suite. Pointer-valued unsigned-long ADD stays at its imported boundary.')
summary=('X86ProducerHeaderRhs now proves the actual RHS evaluations and pointer casts of all 19 original header assignments. Row 8 uses array decay of the original one-element volatile unsigned-long shared tag-word array. The GPR-union field case and other address-of expressions retain their real source evaluations and allocation binding premises.')
receipt={'before_head':initial,'proof_commit':proof,'production_commit':None,'production_lines':{'added':0,'removed':0},'proof_lines':{'added':added,'removed':removed},'before_counts':before,'after_counts':after,'count_kind':'application-specific source modules/theorem declarations; full dependency scan pending','compiled_modules':['X86ProducerHeaderRhs'],'compiler_receipts':{'X86ProducerHeaderRhs':record},'queries':query,'closure_query_count':5,'sorryAx':False,'Lean_ofReduceBool':False,'closure_axioms':['propext','Classical.choice','Quot.sound'],'stock_verifier_loads':0,'verification_tool_commit_used':None,'timing_runs':0,'full_scan_rerun':False,'retained_1317_query_suite_rerun':False,'complete_task':False,'completed_step':'producer header RHS and pointer-cast migration','next':next_step,'external_blockers':[],'remaining_proof_blockers':['HeaderStore/Initialize and downstream header proofs need shared-tagword migration'],'work_mode':'shared formal tree, committed through the task-prescribed private-index helper','build_overlay':'/var/tmp/kprog-tmp/formal32/lean','prerequisite_artifacts':'complete symlink overlay from formal31; RHS module artifact freshly compiled from current source','target_proof_indices':{'before':24,'after':19},'parent_handoff':'/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal31/result.md','diff_review':'proof-only scope; source expressions, allocation binding and existing layout premises retained; added case distinguishes actual array decay from address-of'}
(out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
rows=['# Producer header RHS migration','',summary,'',f'Proof commit: {proof}. Production +0/-0; library proof +{added}/-{removed}.','',
'The module compiles from current source. Five public closure queries depend only on propext, Classical.choice and Quot.sound; sorryAx and Lean.ofReduceBool are absent. The queries cover source_header, source_local, source_separate, rhs_pointer and cast_pointer. Public type queries show Fin 19 for both RHS theorems. One compiler, CPUs 16-19, 8 GiB PSS guard; no cutoff.','',
'| Module | Result | Seconds | Peak PSS KiB |','| --- | --- | ---: | ---: |',
f'| X86ProducerHeaderRhs | pass | {record["seconds"]:.2f} | {record["peak_pss_kib"]:,} |','',
'| Application | Before modules/declarations | After modules/declarations |','| --- | ---: | ---: |']
for app,v in before.items():rows.append(f'| {app} | {v["modules"]}/{v["declarations"]} | {after[app]["modules"]}/{after[app]["declarations"]} |')
rows+=['','Counts are source inventory at the named commits. Full dependency compilation and the retained 1,317-query suite remain pending. Zero stock-verifier loads and timing runs.','',
'Current-source compilation used a complete artifact overlay from formal31 with the RHS object replaced by its newly compiled object. Source hashes, source patches, commands, memory and duration records are retained. The focused diff review retained the source-expression and memory premises. The separate array-decay branch accounts for the added proof lines. No task-owned compiler remains active.','',
'Per the task prompt, this proof-only step was edited in the shared formal tree and committed with the private-index helper.','',next_step,'','No external blocker. The next proof step is the header store migration.','']
(out/'README.md').write_text('\n'.join(rows));(d/'result.md').write_text('\n'.join(rows)+f'\nReceipt: {out.relative_to(repo)}/\n')
for name in ['run.py','PublicQueries.lean','compile.sh','check-closure.sh','receipt.py','compile-v1.out','check-closure.out','proof-commit.out']:shutil.copyfile(d/name,out/name)
shutil.copytree(d/'logs',out/'logs',dirs_exist_ok=True)
print(json.dumps({'proof_commit':proof,'before_counts':before,'after_counts':after,'closure_queries':5,'receipt':str(out)}))
