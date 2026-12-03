from pathlib import Path
import subprocess,json,hashlib,re,shutil
root=Path('/workspaces/repository');d=Path(__file__).parent
out=root/'kprog/formal/results/m5-producer-ghost-initialize-tagword-20261203';out.mkdir(parents=True,exist_ok=True)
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
compiled=json.loads((d/'logs/initialize-v3.json').read_text());qrecord=json.loads((d/'logs/closure.json').read_text());q=(d/'logs/closure.log').read_text()
for r in [compiled,qrecord]:
 assert r['exit']==0 and not r['memory_cutoff']
 for src,h in r['source_hashes'].items():
  p=Path(src);p=p if p.is_absolute() else root/'kprog/formal'/p
  assert hashlib.sha256(p.read_bytes()).hexdigest()==h
assert q.count('depends on axioms')==22 and 'sorryAx' not in q and 'Lean.ofReduceBool' not in q
summary=('X86ProducerGhostInitialize now composes all seven actual volatile ghost stores with CC.Star (CC.Step2 ge). The two context assignments, seven stores and three following assignments reach the original provider suffix. Every ghost readback, Outside frame, caller FrameBelow, permission map and allocation frontier is retained. The new tag_word_read theorem transfers row-zero Mint64/Vlong-zero readback to any SourceLocal witness for original row 8, using uniqueness of the actual allocation environment binding.')
boundary=('The relation is the imported Clight Step2 closure, which admits the original volatile builtins; InternalRun and InternalState are unchanged. The seven stores have 21 explicit transitions and surrounding context has 6+9; the closure carries no step-count index. The retained HeaderComplete prerequisites in the overlay are unchanged build artifacts. No complete dependency scan or full-suite result is claimed.')
next_step=('Start from kprog/formal/KProgFormal/ClightRefinement/X86ProducerInitialPrefix.lean. Its from_call theorem still uses InternalRun ge 613 and Fin 12: migrate it to the Step2 closure with star_trans abiRun.sound setupRun and seven ghost names, retaining ABI readbacks and all frame/access/frontier guarantees. Use X86ProducerGhostInitialize.tag_word_read with ghostReads 0 to obtain the shared numeric tag-word read for any allocated row-8 source. Carry that fact through the provider/setup consumers into X86ProducerHeaderViews and X86ProducerHeaderComplete. Then migrate remaining downstream drafts, run the full dependency scan and retained 1,317-query suite. Pointer-valued unsigned-long ADD remains at its imported boundary. Start with the formal39 artifact overlay at /var/tmp/kprog-tmp/formal39/lean and the formal39 run.py LEAN_PATH; raw scripts and logs are in this receipt directory.')
review=('Proof diff reviewed: one module, +27/-12; production +0/-0. List induction composes the actual store certificates and preserves earlier readbacks using derived local separation. Existing prefix/suffix InternalRun certificates are converted with their sound theorem. The tag read introduces no independent initialized-memory assumption: its premise is the row-zero read already returned by initialization. No new axiom, runtime check, source transformation or verifier change.')
record={'before_head':before,'proof_commit':proof,'production_commit':None,'production_lines':{'added':0,'removed':0},'proof_lines':{'added':27,'removed':12},'before_counts':bc,'after_counts':ac,'count_kind':'application-specific source modules/theorem declarations; not full-build counts','compiler_receipt':compiled,'queries':qrecord,'closure_query_count':22,'sorryAx':False,'Lean_ofReduceBool':False,'new_axioms':0,'stock_verifier_loads':0,'timing_runs':0,'verification_tool_commit_used':None,'completed_step':'seven-store ghost initializer composition and derived shared tag-word read','complete_task':False,'next':next_step,'boundary':boundary,'external_blockers':[],'build_overlay':'/var/tmp/kprog-tmp/formal39/lean','prerequisite_artifacts':'resolved links to retained formal37/formal38 artifacts; GhostInitialize freshly compiled','failed_attempts':'v1 located Lean package-root overlay resolution; v2 initializer compiled after resolving prerequisite links; v3 added tag_word_read and compiled','diff_review':review}
(out/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
rows=['# Producer shared tag-word initialization','',summary,'',f'Proof commit: {proof}. Production +0/-0; library proof +27/-12.','',boundary,'','Twenty-two public closure queries pass without sorryAx or Lean.ofReduceBool. Existing CC.externalFunctionsSem and CC.inlineAssemblySem remain alongside propext, Classical.choice and Quot.sound. No new axiom.','','| Module | Result | Seconds | Peak PSS KiB |','| --- | --- | ---: | ---: |',f'| X86ProducerGhostInitialize | pass | {compiled["seconds"]:.2f} | {compiled["peak_pss_kib"]:,} |','','One compiler on CPUs 16-19, at most two Lean threads, under the inherited 8 GiB memory guard; no cutoff. Full dependency scan and 1,317-query suite remain pending.','','| Application | Before modules/declarations | After modules/declarations |','| --- | ---: | ---: |']
for app,v in bc.items():rows.append(f'| {app} | {v["modules"]}/{v["declarations"]} | {ac[app]["modules"]}/{ac[app]["declarations"]} |')
rows+=['','Counts are source inventory at the named commits. Zero stock-verifier loads and timing runs.','',review,'',next_step,'','No external blocker. The next proof dependency is the initial-prefix consumer of the migrated initializer.','']
(out/'README.md').write_text('\n'.join(rows));(d/'result.md').write_text('\n'.join(rows)+f'\nReceipt: {out.relative_to(root)}/\n')
for name in ['run.py','PublicQueries.lean','compile-initialize.sh','compile-initialize-v2.sh','compile-initialize-v3.sh','check-closure.sh','receipt.py','compile-initialize.out','compile-initialize-v2.out','compile-initialize-v3.out','check-closure.out','proof-commit.out']:
 shutil.copyfile(d/name,out/name)
shutil.copytree(d/'logs',out/'logs',dirs_exist_ok=True)
(d/'receipt-message.txt').write_text('Record producer shared-tagword initializer proof and handoff\n\nRetain compilation, 22 closure checks, source inventory counts and the\nnext initial-prefix migration boundary.\n')
print(json.dumps({'proof_commit':proof,'before_counts':bc,'after_counts':ac,'closure_queries':22,'receipt':str(out)}))
