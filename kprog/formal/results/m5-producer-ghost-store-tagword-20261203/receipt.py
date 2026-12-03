from pathlib import Path
import subprocess,json,hashlib,re,shutil
root=Path('/workspaces/repository');d=Path(__file__).parent
out=root/'kprog/formal/results/m5-producer-ghost-store-tagword-20261203';out.mkdir(parents=True,exist_ok=True)
def git(*a):return subprocess.check_output(['git',*a],cwd=root,text=True).strip()
before=(d/'start-head.txt').read_text().strip();proof=re.search(r'pushed ([0-9a-f]{40})',(d/'proof-commit.out').read_text()).group(1)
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
compiled=json.loads((d/'logs/store-v6.json').read_text());qrecord=json.loads((d/'logs/closure.json').read_text());q=(d/'logs/closure.log').read_text()
for r in [compiled,qrecord]:
 assert r['exit']==0 and not r['memory_cutoff']
 for src,h in r['source_hashes'].items():
  p=Path(src);p=p if p.is_absolute() else root/'kprog/formal'/p
  assert hashlib.sha256(p.read_bytes()).hexdigest()==h
assert q.count('depends on axioms')==19 and 'sorryAx' not in q and 'Lean.ofReduceBool' not in q
next_step=('Start with kprog/formal/KProgFormal/ClightRefinement/X86ProducerGhostInitialize.lean. Change run_rows and both public theorems from Fin 12 to Fin 7 and from InternalRun to CC.Star (CC.Step2 ge), using star_trans and to_ghosts.sound/after_ghosts.sound. Seven stores execute 21 explicit transitions, and the surrounding 6/9 context transitions make 36; the closure itself has no transition-count index. Retain every readback, Outside frame, FrameBelow, access and frontier guarantee. Specialize the final read to ghost row 0, whose source row is 8, to derive the numeric Mint64/Vlong-zero tag-word read. Then carry it through provider/setup to HeaderViews/HeaderComplete, migrate downstream drafts and any consumers requiring InternalRun, run the full dependency scan and retained 1,317-query suite. Pointer-valued unsigned-long ADD stays at its imported boundary.')
summary=('X86ProducerGhostStore now proves the actual seven volatile ghost stores: one shared tag word and six null-pointer locals, using their Fin 7 source mapping and Mint64/Vlong zero. The complete original x86 program supplies a kernel-checked global-qualifier certificate, deriving the nonvolatile-block rule without an added premise. Imported CC.Step.builtin and CC.VolatileStoreSem perform the real memory store. Readbacks, name-derived local separation, all-other-block frames, caller frame, access permissions and allocation frontier are retained.')
boundary=('The public store result uses the imported CC.Star (CC.Step2 ge) relation because InternalState explicitly excludes every Sbuiltin. Its proof has three explicit transitions. InternalState and InternalRun are unchanged. X86ProducerGhostInitialize still has the inherited twelve-row/InternalRun contract and needs migration; no initializer or full-scan completion is claimed.')
review=('One proof module reviewed: +105/-32. The seven-row source mapping is imported unchanged; the original EF_vstore is executed without replacement. The tag array address and six pointer-local addresses evaluate to their allocated blocks. Actual program global qualifiers derive the volatile-store nonvol rule. The stock Step2 closure replaces the inapplicable InternalRun certificate; all memory guarantees remain. No new axiom or production change.')
record={'before_head':before,'proof_commit':proof,'production_commit':None,'production_lines':{'added':0,'removed':0},'proof_lines':{'added':105,'removed':32},'before_counts':bc,'after_counts':ac,'count_kind':'application-specific source modules/theorem declarations; not full-build counts','compiler_receipt':compiled,'queries':qrecord,'closure_query_count':19,'sorryAx':False,'Lean_ofReduceBool':False,'new_axioms':0,'stock_verifier_loads':0,'timing_runs':0,'verification_tool_commit_used':None,'completed_step':'seven-store volatile producer ghost store proof','complete_task':False,'next':next_step,'boundary':boundary,'external_blockers':[],'build_overlay':'/var/tmp/kprog-tmp/formal38/lean','prerequisite_artifacts':'formal37 overlay linked to resolved existing prerequisite artifacts; GhostStore freshly compiled; full dependency scan pending','failed_attempts':'v1 missing overlay import; v2-v5 located address evaluation, argument casts, closure trace parameter and InternalRun builtin exclusion; v6 compiled','diff_review':review}
(out/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
rows=['# Producer volatile ghost store proof','',summary,'',f'Proof commit: {proof}. Production +0/-0; library proof +105/-32.','',boundary,'','Nineteen public closure queries pass without sorryAx or Lean.ofReduceBool. Existing CC.externalFunctionsSem and CC.inlineAssemblySem remain alongside propext, Classical.choice and Quot.sound. No new axiom.','','| Module | Result | Seconds | Peak PSS KiB |','| --- | --- | ---: | ---: |',f'| X86ProducerGhostStore | pass | {compiled["seconds"]:.2f} | {compiled["peak_pss_kib"]:,} |','','One compiler on CPUs 16-19 under the inherited 8 GiB memory guard; no cutoff. Prerequisites use the retained formal37 overlay. The full dependency scan and 1,317-query suite remain pending.','','| Application | Before modules/declarations | After modules/declarations |','| --- | ---: | ---: |']
for app,v in bc.items():rows.append(f'| {app} | {v["modules"]}/{v["declarations"]} | {ac[app]["modules"]}/{ac[app]["declarations"]} |')
rows+=['','Counts are source inventory at the named commits. Zero stock-verifier loads and timing runs.','',review,'',next_step,'','No external blocker. The next proof dependency is initializer composition through volatile builtins.','']
(out/'README.md').write_text('\n'.join(rows));(d/'result.md').write_text('\n'.join(rows)+f'\nReceipt: {out.relative_to(root)}/\n')
for name in ['run.py','PublicQueries.lean','compile-store.sh','compile-store-v2.sh','compile-store-v3.sh','compile-store-v4.sh','compile-store-v5.sh','compile-store-v6.sh','check-closure.sh','receipt.py','compile-store.out','compile-store-v2.out','compile-store-v3.out','compile-store-v4.out','compile-store-v5.out','compile-store-v6.out','check-closure.out','proof-commit.out']:
 shutil.copyfile(d/name,out/name)
shutil.copytree(d/'logs',out/'logs',dirs_exist_ok=True)
print(json.dumps({'proof_commit':proof,'before_counts':bc,'after_counts':ac,'closure_queries':19,'receipt':str(out)}))
