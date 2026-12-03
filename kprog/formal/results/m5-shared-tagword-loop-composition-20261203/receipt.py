from pathlib import Path
import subprocess,json,re,hashlib,shutil
repo=Path('/workspaces/repository');d=Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal23')
out=repo/'kprog/formal/results/m5-shared-tagword-loop-composition-20261203'
out.mkdir(parents=True,exist_ok=True)
def git(*args):return subprocess.check_output(['git',*args],cwd=repo,text=True).strip()
proof=re.search(r'commit.sh: pushed ([a-f0-9]{40})',(d/'proof-commit.out').read_text())[1]
initial=(d/'start-head.txt').read_text().strip()
source='kprog/formal/KProgFormal/ClightRefinement/X86CallFrameClearWord.lean'
def counts_at(rev):
 paths=git('ls-tree','-r','--name-only',rev,'--','kprog/formal/KProgFormal/ClightRefinement').splitlines()
 counts={}
 for app in ['Cilium','BCC','Katran','OTel','Tetragon','Tracee']:
  ps=[p for p in paths if app in Path(p).name and p.endswith('.lean')]
  counts[app]={'modules':len(ps),'declarations':sum(len(re.findall(r'(?m)^(?:(?:private|protected|noncomputable) )*(?:theorem|lemma)\s',git('show',rev+':'+p))) for p in ps)}
 return counts
before=counts_at(initial);after=counts_at(proof)
final=json.loads((d/'logs/compose-v3.json').read_text());query=json.loads((d/'logs/compose-queries.json').read_text());qlog=(d/'logs/compose-queries.log').read_text()
assert final['exit']==query['exit']==0
assert not (d/'logs/compose-v3.log').read_text().strip()
sourcehash=hashlib.sha256((repo/source).read_bytes()).hexdigest()
assert sourcehash==final['source_hashes']['KProgFormal/ClightRefinement/X86CallFrameClearWord.lean']
assert hashlib.sha256(subprocess.check_output(['git','show',proof+':'+source],cwd=repo)).hexdigest()==sourcehash
assert qlog.count('depends on axioms:')==19 and not any(x in qlog for x in ['sorryAx','Lean.ofReduceBool','error:'])
numstat=git('diff','--numstat',proof+'^',proof,'--',source).split()
assert before==after
next_step='Use X86CallFrameClearWord.execute_stores and stable_temps to migrate X86CallFrameClear.execute/selected: construct the two Mint64 store witnesses from writable rights, retain shared-word and null-pointer readbacks plus the outside-target frame, and compose the actual guard. Then thread the numeric shared tag word through X86CallFrameComplete View/Separated/stage_run and its six-stage chain, migrate the 41 formal16 drafts, and run the full dependency scan and closure queries.'
receipt={'before_head':initial,'proof_commit':proof,'observed_head':git('rev-parse','HEAD'),
'before_counts':before,'after_counts':after,'count_kind':'application-specific source modules/theorem declarations at each commit, not a fresh full build',
'production_lines':{'added':0,'removed':0},'library_proof_lines':{'added':int(numstat[0]),'removed':int(numstat[1])},
'new_public_theorems':2,'new_library_modules':0,
'step':'Compose both original nested clearing loops for every slot through all nine source commands; prove binding/raw-SP temporary stability',
'complete_task':False,'new_library_scan':False,'public_queries':19,'sorryAx':False,'Lean_ofReduceBool':False,
'imported_semantic_axioms':['CC.externalFunctionsSem','CC.inlineAssemblySem'],
'compiler':final,'query_compiler':query,'source_sha256':sourcehash,
'stock_verifier_loads':0,'timing_runs':0,
'retained_library_public_queries':1317,'retained_library_queries_rerun':False,
'retained_library_queries_receipt':'kprog/formal/results/m5-config-byte-name-segments-20261203/receipt.json',
'retained_full_scan':{'modules':2166,'successful_builds':7,'reused':1804,'failed':2,'blocked':353,
'receipt':'kprog/formal/results/m5-full-library-migration-20261203/receipt.json'},
'next':next_step,'blockers':[]}
(out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
for name in ['PublicQueries.lean','run.py','receipt.py']:shutil.copyfile(d/name,out/name)
(out/'logs').mkdir(exist_ok=True)
for p in (d/'logs').iterdir():
 if p.is_file():shutil.copyfile(p,out/'logs'/p.name)
rows=['# Shared tag-word clearing loop composition','',
'X86CallFrameClearWord.execute_stores composes all nine commands through both original nested loops for every slot. The exact source mask clears the selected four-bit nibble. The pointer read after the shared-word store follows from the initial binding field and memory preservation. The theorem takes the two memory-store witnesses; deriving those witnesses from writable rights is the next step. stable_temps preserves the binding and raw-SP inputs. Volatile builtins compose through CC.Star over the existing Step2 relation.','',
f'Proof commit: {proof}. Production +0/-0; library proof +{numstat[0]}/-{numstat[1]}; two public theorems added.','',
f'Nineteen public theorem closure queries pass without sorryAx or Lean.ofReduceBool. Existing imported CC.externalFunctionsSem and CC.inlineAssemblySem remain in the reported closures. Compilation: {final["seconds"]:.2f} seconds, peak PSS {final["peak_pss_kib"]:,} KiB; CPUs 16-19, one compiler, existing 8 GiB guard. Zero stock-verifier loads and timing runs.','',
'| Application | Before modules/declarations | After modules/declarations |','| --- | ---: | ---: |']
for app,v in before.items():rows.append(f'| {app} | {v["modules"]}/{v["declarations"]} | {after[app]["modules"]}/{after[app]["declarations"]} |')
rows+=['','Counts are application-specific source inventory at the named commits; shared helper growth is reported separately. Full-library compilation and the retained 1,317-query suite were not rerun.','',next_step,'',
'Start from KProgFormal/ClightRefinement/X86CallFrameClearWord.lean, X86CallFrameClear.lean and X86CallFrameComplete.lean. The old clear module has its old byte-tag contract; replacing it is still pending. Volatile builtins require Step2 closure, so the migrated full call-frame proof must use CC.Star rather than InternalRun for those steps.','',
'Downstream drafts and scan drivers: /workspaces/.agent-state/kprog-lanes/coordinator/cx/formal16/pending-shared-tagword.patch, library-readonly.py, topo-guarded-initial.py and direct-cache.json. Pointer-valued unsigned-long ADD stays at its imported boundary. No external blocker.','']
(out/'README.md').write_text('\n'.join(rows))
(d/'result.md').write_text('\n'.join(rows)+f'\nReceipt: {out.relative_to(repo)}/\n')
print(json.dumps({'proof':proof,'before_counts':before,'after_counts':after,'public_queries':19,'proof_lines':numstat[:2]}))
