from pathlib import Path
import subprocess,json,re,shutil,hashlib
root=Path('/workspaces/repository')
d=Path(__file__).parent
out=root/'kprog/formal/results/m5-producer-first-input-tagword-20261203'
out.mkdir(parents=True,exist_ok=True)
def git(*a):return subprocess.check_output(['git',*a],cwd=root,text=True).strip()
before=(d/'start-head.txt').read_text().strip()
proof=re.search(r'pushed ([0-9a-f]{40})',(d/'proof-commit.out').read_text()).group(1)
def counts(rev):
 prefix='kprog/formal/KProgFormal/ClightRefinement'
 paths=git('ls-tree','-r','--name-only',rev,'--',prefix).splitlines()
 decls=git('grep','-n','-E',r'^(private |protected |noncomputable )*(theorem|lemma)[[:space:]]',rev,'--',prefix).splitlines()
 result={}
 for app in ['Cilium','BCC','Katran','OTel','Tetragon','Tracee']:
  ps={p for p in paths if app in Path(p).name and p.endswith('.lean')}
  result[app]={'modules':len(ps),'declarations':sum(line.split(':',3)[1] in ps for line in decls)}
 return result
bc,ac=counts(before),counts(proof)
records={label:json.loads((d/'logs'/(label+'.json')).read_text()) for label in ['first-input-v2','first-input-prefix-v2','closure']}
for r in records.values():
 assert r['exit']==0 and not r['memory_cutoff']
 for name,h in r['source_hashes'].items():
  p=Path(name);p=p if p.is_absolute() else root/'kprog/formal'/p
  assert hashlib.sha256(p.read_bytes()).hexdigest()==h
q=(d/'logs/closure.log').read_text()
assert len(re.findall("^'[^']+' (?:depends on axioms:|does not depend on any axioms)",q,re.M))==27
assert 'sorryAx' not in q and 'Lean.ofReduceBool' not in q
diff=git('diff','--numstat',before,proof,'--','kprog/formal/KProgFormal/ClightRefinement/X86ProducerFirstInput.lean','kprog/formal/KProgFormal/ClightRefinement/X86ProducerFirstInputPrefix.lean')
added=sum(int(line.split()[0]) for line in diff.splitlines())
removed=sum(int(line.split()[1]) for line in diff.splitlines())
assert (added,removed)==(12,7)
summary=('X86ProducerFirstInputPrefix.from_call now composes the initial imported Clight Step2 closure with the five actual first-input entry transitions. The same execution preserves the derived zero-valued shared tag-word read for every allocated row-eight SourceLocal, together with ABI/ghost readbacks, current context inputs, caller FrameBelow, permissions and allocation frontier. X86ProducerFirstInput uses a noncomputable section for source-dependent definitions.')
review=('Proof review: two library modules, +12/-7; production +0/-0. The first-input entry remains its existing five-step InternalRun, composed through its sound closure. The shared-word observation is passed directly from the initialized prefix on the same unchanged heap. No initialized-memory premise, provider-outcome premise or axiom is added. Imported closure assumptions remain propext, Classical.choice, Quot.sound, CC.externalFunctionsSem and CC.inlineAssemblySem.')
boundary=('This completes the first-input-prefix migration step. The full dependency scan, including the 353 previously blocked modules, and the retained 1,317-query suite remain pending. The 24 inherited closure queries use retained downstream HeaderComplete artifacts; three queries cover the freshly rebuilt first-input binding, entry and prefix. These focused builds do not establish that downstream sources compile. Pointer-valued unsigned-long ADD remains at its imported boundary.')
next_step=('Start from kprog/formal/KProgFormal/ClightRefinement/X86ProducerRaxPrefix.lean and its X86ProducerRaxReturn.lean / X86ProducerGprStore.lean prerequisite proofs, then X86ProducerGprPrefix.lean. Rebuild their dependency chain against /var/tmp/kprog-tmp/formal41/lean using this receipt run.py LEAN_PATH. Migrate the RAX/GPR consumers to the shared-tagword layout: consume the added tagWord tuple member, compose the prefix closure directly instead of prefixRun.sound, use Fin 7 ghost names and Fin 19 source rows, and derive/preserve the actual shared-word reads and writes through provider Outcome.frame and store frames. Carry these observations through the later setup prefixes into HeaderViews/HeaderComplete. Then migrate remaining retained drafts, run the full dependency scan and the 1,317-query suite.')
record={'before_head':before,'proof_commit':proof,'production_commit':None,'production_lines':{'added':0,'removed':0},'proof_lines':{'added':added,'removed':removed},'before_counts':bc,'after_counts':ac,'count_kind':'application-specific source modules/theorem declarations, not full-build counts','runs':records,'closure_query_count':27,'fresh_first_input_query_count':3,'inherited_query_count':24,'sorryAx':False,'Lean_ofReduceBool':False,'new_axioms':0,'stock_verifier_loads':0,'timing_runs':0,'verification_tool_commit_used':None,'completed_step':'first-input entry recompilation and prefix closure/tag-word propagation','complete_task':False,'next':next_step,'boundary':boundary,'external_blockers':[],'build_overlay':'/var/tmp/kprog-tmp/formal41/lean','prerequisite_artifacts':'resolved links to retained formal40 overlay artifacts; FirstInput and FirstInputPrefix freshly compiled','failed_attempts':'Initial FirstInput recompilation reported source-dependent noncomputable definitions. Adding a noncomputable section resolved those failures; the second build passed. Raw attempt retained.','diff_review':review}
(out/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
rows=['# Producer first-input shared tag word','',summary,'',f'Proof commit: {proof}. Production +0/-0; library proof +12/-7.','',review,'','Twenty-seven public axiom queries pass without sorryAx or Lean.ofReduceBool. No new axiom.','','| Module | Result | Seconds | Peak PSS KiB |','| --- | --- | ---: | ---: |']
for label,name in [('first-input-v2','X86ProducerFirstInput'),('first-input-prefix-v2','X86ProducerFirstInputPrefix')]:
 r=records[label];rows.append(f'| {name} | pass | {r["seconds"]:.2f} | {r["peak_pss_kib"]:,} |')
rows+=['','One compiler at a time on CPUs 16-19, two Lean threads, under the inherited 8 GiB guard; no cutoff.','','| Application | Before modules/declarations | After modules/declarations |','| --- | ---: | ---: |']
for app,v in bc.items():rows.append(f'| {app} | {v["modules"]}/{v["declarations"]} | {ac[app]["modules"]}/{ac[app]["declarations"]} |')
rows+=['','Counts are source inventory at the named commits. Zero stock-verifier loads and timing runs.','',boundary,'',next_step,'','No external blocker. The next proof dependency is the RAX/GPR consumer of the migrated first-input prefix.','']
(out/'README.md').write_text('\n'.join(rows))
(d/'result.md').write_text('\n'.join(rows)+f'\nReceipt: {out.relative_to(root)}/\n')
for name in ['run.py','PublicQueries.lean','prepare.py','queries.py','fix-input.py','validate.py','compile-first-input.sh','compile-first-input-v2.sh','check-closure.sh','receipt.py','compile-first-input.out','compile-first-input-v2.out','check-closure.out','proof-commit.out','start-head.txt']:
 shutil.copyfile(d/name,out/name)
shutil.copytree(d/'logs',out/'logs',dirs_exist_ok=True)
(d/'receipt-message.txt').write_text('Record first-input shared-tagword proof and next migration\n\nRetain both focused builds, 27 axiom queries, source counts, raw logs\nand the RAX/GPR continuation boundary.\n')
print(json.dumps({'proof_commit':proof,'before_counts':bc,'after_counts':ac,'closure_queries':27,'receipt':str(out)}))
