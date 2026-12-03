from pathlib import Path
import subprocess,json,hashlib,re,shutil
root=Path('/workspaces/repository');d=Path(__file__).parent
out=root/'kprog/formal/results/m5-producer-initial-prefix-tagword-20261203'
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
compile_record=json.loads((d/'logs/initial-prefix-v2.json').read_text())
query_record=json.loads((d/'logs/closure.json').read_text())
q=(d/'logs/closure.log').read_text()
for r in [compile_record,query_record]:
 assert r['exit']==0 and not r['memory_cutoff']
 for name,h in r['source_hashes'].items():
  p=Path(name);p=p if p.is_absolute() else root/'kprog/formal'/p
  assert hashlib.sha256(p.read_bytes()).hexdigest()==h
assert q.count('depends on axioms')==24 and 'sorryAx' not in q and 'Lean.ofReduceBool' not in q
summary=('X86ProducerInitialPrefix.from_call now composes the actual ABI InternalRun sound closure and the seven-store Step2 setup closure. Its name-separation certificate uses seven ghost locals, and its result derives the numeric shared tag-word read for every allocated row-eight SourceLocal from ghostReads 0. ABI readbacks, ghost readbacks, typed context inputs, caller FrameBelow, permissions and allocation frontier are preserved.')
boundary=('This completes the initial-prefix migration step. It does not establish a full dependency scan: downstream producer consumers still use the earlier tuple, indexed-run and local-row contracts. The retained HeaderComplete prerequisite artifacts used by the closure query are unchanged. The full scan including 353 blocked modules and the retained 1,317-query suite remain pending. Pointer-valued unsigned-long ADD remains at its imported boundary.')
next_step=('Start with X86ProducerFirstInput.lean and X86ProducerFirstInputPrefix.lean in kprog/formal/KProgFormal/ClightRefinement/. Recompile FirstInput against the new initial prefix, then migrate FirstInputPrefix.from_call from InternalRun 618 to CC.Star (CC.Step2 ge), compose run with enter.sound, and pass the derived tagWord conjunct unchanged. Next migrate X86ProducerRaxPrefix and X86ProducerGprPrefix: consume the added tagWord result, compose prefix closures directly rather than .sound, use Fin 7 ghost names and Fin 19 source rows, and preserve the shared-word read through provider Outcome.frame and store outside facts. Thread the read through later setup prefixes into HeaderViews/HeaderComplete. Then migrate remaining drafts, run the full dependency scan and the 1,317-query suite. Start with the /var/tmp/kprog-tmp/formal40/lean artifact overlay and this receipt run.py LEAN_PATH.')
review=('Proof review: one library module, +10/-7; production +0/-0. The conclusion uses the imported Clight Step2 closure already used by the volatile initializer. No axiom or initialized-memory premise is added. The shared-word read follows from the existing initializer via allocation-binding uniqueness. All prior memory/frame guarantees remain. Closure axioms are propext, Classical.choice, Quot.sound, CC.externalFunctionsSem and CC.inlineAssemblySem.')
record={'before_head':before,'proof_commit':proof,'production_commit':None,'production_lines':{'added':0,'removed':0},'proof_lines':{'added':10,'removed':7},'before_counts':bc,'after_counts':ac,'count_kind':'application-specific source modules/theorem declarations, not full-build counts','compiler_receipt':compile_record,'queries':query_record,'closure_query_count':24,'sorryAx':False,'Lean_ofReduceBool':False,'new_axioms':0,'stock_verifier_loads':0,'timing_runs':0,'verification_tool_commit_used':None,'completed_step':'initial-prefix closure composition and derived shared tag-word result','complete_task':False,'next':next_step,'boundary':boundary,'external_blockers':[],'build_overlay':'/var/tmp/kprog-tmp/formal40/lean','prerequisite_artifacts':'resolved links to retained formal39 overlay artifacts; InitialPrefix freshly compiled','failed_attempts':'Initial compile found ASCII replacement of Unicode patterns by the local PowerShell pipe; UTF-8 transport corrected both missed replacements and the next compile passed. Raw attempt retained.','diff_review':review}
(out/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
rows=['# Producer initial-prefix shared tag word','',summary,'',f'Proof commit: {proof}. Production +0/-0; library proof +10/-7.','',review,'','Twenty-four public closure queries pass without sorryAx or Lean.ofReduceBool. No new axiom.','','| Module | Result | Seconds | Peak PSS KiB |','| --- | --- | ---: | ---: |',f'| X86ProducerInitialPrefix | pass | {compile_record["seconds"]:.2f} | {compile_record["peak_pss_kib"]:,} |','','One compiler on CPUs 16-19, two Lean threads, under the inherited 8 GiB guard; no cutoff.','','| Application | Before modules/declarations | After modules/declarations |','| --- | ---: | ---: |']
for app,v in bc.items():rows.append(f'| {app} | {v["modules"]}/{v["declarations"]} | {ac[app]["modules"]}/{ac[app]["declarations"]} |')
rows+=['','Counts are source inventory at the named commits. Zero stock-verifier loads and timing runs.','',boundary,'',next_step,'','No external blocker. The next proof dependency is the first-input/provider consumer of the migrated initial prefix.','']
(out/'README.md').write_text('\n'.join(rows));(d/'result.md').write_text('\n'.join(rows)+f'\nReceipt: {out.relative_to(root)}/\n')
for name in ['run.py','PublicQueries.lean','compile-prefix.sh','compile-prefix-v2.sh','check-closure.sh','receipt.py','compile-prefix.out','compile-prefix-v2.out','check-closure.out','proof-commit.out','prepare.py','fix-prefix.py','start-head.txt']:
 shutil.copyfile(d/name,out/name)
shutil.copytree(d/'logs',out/'logs',dirs_exist_ok=True)
(d/'receipt-message.txt').write_text('Record initial-prefix shared-tagword proof and handoff\n\nRetain compilation, 24 closure queries, source counts and raw logs,\nwith the next first-input/provider migration boundary.\n')
print(json.dumps({'proof_commit':proof,'before_counts':bc,'after_counts':ac,'closure_queries':24,'receipt':str(out)}))
